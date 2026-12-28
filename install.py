"""Install FounderLoop into a new folder or a clean existing Git project.

    python3 install.py PROJECT            # Lite: notebook and assistant rules only
    python3 install.py --pro PROJECT      # Pro: adds the monitor, checks and dashboard
    python3 install.py --github ...       # also add the GitHub plan check and weekly reminder
    python3 install.py --dry-run ...      # show the plan, change nothing

Lite needs no monitor. Pro needs Git and Python 3.10+.
Existing assistant instruction files (AGENTS.md, CLAUDE.md, GEMINI.md, Copilot) are kept:
FounderLoop's rules are appended between marker comments. Running --pro on a Lite project
upgrades it in place and keeps every note. Nothing is ever committed.
"""
from pathlib import Path as P
import argparse, re, shutil, subprocess as sp, sys

BLOCK = re.compile(r'<!-- FounderLoop:start[^>]*-->.*?<!-- FounderLoop:end -->', re.S)
MARKED = {'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', '.github/copilot-instructions.md'}


def stop(msg):
    sys.exit('Stopped. ' + msg + ' No changes were made.')


def files_in(folder):
    return {p.relative_to(folder).as_posix(): p for p in sorted(folder.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors='replace')  # older Windows consoles cannot print every character
    parser = argparse.ArgumentParser(description='Install FounderLoop into a project folder.')
    parser.add_argument('project', type=P)
    parser.add_argument('--pro', action='store_true', help='also install the monitor, checks and dashboard')
    parser.add_argument('--github', action='store_true', help='also add the GitHub plan check and weekly improvement reminder')
    parser.add_argument('--dry-run', action='store_true', help='show what would happen without changing anything')
    args = parser.parse_args()
    base = P(__file__).resolve().parent
    dst = args.project.expanduser().resolve()
    if sys.version_info < (3, 10):
        stop('Install Python 3.10 or newer.')
    has_git = bool(shutil.which('git'))
    if args.pro and not has_git:
        stop('FounderLoop Pro needs Git. Install Git, or run without --pro for Lite.')
    if dst == base or base in dst.parents or dst in base.parents:
        stop('Choose a project folder outside the FounderLoop kit.')
    lite, pro = files_in(base / 'Lite'), files_in(base / 'Pro')
    if not lite or not pro:
        stop('The kit is incomplete. Download it again.')
    if (base / 'Pro/product-knowledge/.founderloop/events.jsonl').stat().st_size:
        stop('This kit has been used. Download a fresh, blank copy.')
    source = {**lite, **pro} if args.pro else dict(lite)
    if args.github:
        source.update(files_in(base / 'GitHub'))

    def git(*a):
        return sp.run(['git', '-C', str(dst), *a], capture_output=True, text=True)

    if dst.exists() and not dst.is_dir():
        stop('The project path is a file. Choose a folder.')
    existing = dst.exists() and any(dst.iterdir())
    if existing:
        top = git('rev-parse', '--show-toplevel') if has_git else None
        if not top or top.returncode or P(top.stdout.strip()).resolve() != dst:
            stop('Use an empty folder or the top folder of a Git project, so every change can be reviewed and undone.')
        status = git('status', '--porcelain')
        if status.returncode or status.stdout.strip():
            stop('Save (commit) or set aside your pending changes first, so this install can be reviewed on its own.')
    hub_only = args.github and (dst / 'product-knowledge').is_dir() and not (dst / '.github/workflows/founderloop.yml').exists() \
        and (not args.pro or (dst / '.product-framework/loop.py').exists())
    if hub_only:
        source = files_in(base / 'GitHub')  # add the GitHub check to a project that already has FounderLoop
    elif (dst / '.product-framework/loop.py').exists():
        stop('FounderLoop Pro is already installed here. To update it, see product-knowledge/ADVANCED.md.')
    agents = (dst / 'AGENTS.md').read_text(encoding='utf-8') if (dst / 'AGENTS.md').is_file() else ''
    upgrading = 'FounderLoop:start lite' in agents and not hub_only
    if upgrading and not args.pro:
        stop('FounderLoop Lite is already installed here. Use --pro to upgrade.')
    new_repo = has_git and not (dst / '.git').exists()
    if new_repo:
        ancestor = dst
        while not ancestor.exists():
            ancestor = ancestor.parent
        if sp.run(['git', '-C', str(ancestor), 'rev-parse', '--show-toplevel'], capture_output=True).returncode == 0:
            stop('This folder is inside another Git project. Choose a folder outside it.')

    plan = []  # (action, relative path, new bytes)
    for rel, src in source.items():
        q = dst / rel
        data = src.read_bytes()
        if q.is_symlink() or (q.exists() and q.resolve() != q):
            stop(f'{rel} is a link. Resolve it by hand.')
        if not q.exists():
            plan.append(('create', rel, data))
            continue
        if q.read_bytes() == data:
            continue
        if rel in MARKED:
            old = q.read_text(encoding='utf-8')
            ours = BLOCK.search(data.decode('utf-8')).group(0)
            found = BLOCK.search(old)
            if not found:
                plan.append(('append rules to', rel, (old.rstrip('\n') + '\n\n' + ours + '\n').encode('utf-8')))
            elif found.group(0) == ours:
                continue
            elif upgrading and rel in lite and found.group(0) == BLOCK.search(lite[rel].read_text(encoding='utf-8')).group(0):
                plan.append(('upgrade rules in', rel, old.replace(found.group(0), ours).encode('utf-8')))
            else:
                stop(f'The FounderLoop section in {rel} was edited. Merge it by hand on a separate branch.')
        elif upgrading and rel in lite:
            continue  # the founder's own notes from Lite; keep them
        else:
            stop(f'{rel} already exists and differs. Merge it by hand on a separate branch.')

    edition = 'GitHub check' if hub_only else 'Pro' if args.pro else 'Lite'
    print(f'FounderLoop {edition} → {dst}')
    created = 0
    for action, rel, _ in plan:
        if action == 'create':
            created += 1
        else:
            print(f'  will {action} {rel}')
    print(f'  will create {created} files' + (' (your existing notes are kept)' if upgrading else ''))
    if args.dry_run:
        print('Dry run only. Nothing changed.')
        return
    dst.mkdir(parents=True, exist_ok=True)
    if new_repo:
        sp.run(['git', 'init', '-q', str(dst)], check=True)
    for action, rel, data in plan:
        q = dst / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        with q.open('xb' if action == 'create' else 'wb') as f:
            f.write(data)
    if args.pro and not hub_only:
        for action in ('sync', 'check'):
            sp.run([sys.executable, '-I', '.product-framework/loop.py', action], cwd=dst, check=True)
    print(f'\nInstalled FounderLoop {edition}. Nothing was committed; review the changes with Git before saving them.')
    if args.github:
        print('GitHub: the plan check runs on pull requests once these files are on your main branch.')
        print('  Saving them needs permission to change GitHub workflows. If a push is refused, add them on github.com.')
    if hub_only:
        return
    print('Next steps:')
    print('  1. Open', dst / 'MY-NOTEBOOK.html', 'in Chrome or Edge, choose this folder, and fill in step 1.')
    print('  2. Tell your coding assistant: "Read AGENTS.md and tell me where we are."')
    if args.pro:
        print('  3. Open', dst / 'MY-PRODUCT.html', 'in a browser after each session.')
        print('     Optional: start the background monitor with  python3 -I .product-framework/loop.py on')
    else:
        print('  3. After each session, read the newest entry in product-knowledge/03-PROJECT-MEMORY/HANDOFF-LOG.md')


if __name__ == '__main__':
    main()
