"""FounderLoop plan check. Compares a change with the founder's notebook.

    python .github/founderloop/plan_check.py BASE_COMMIT

Prints a plain-language report (also to the GitHub summary when available) and
exits 1 when something must be fixed before the change is accepted.
"""
import os, re, subprocess as sp, sys

K = 'product-knowledge/'
LOG, PROPOSALS, EXAMPLES, IDEA = (K + p for p in ('03-PROJECT-MEMORY/HANDOFF-LOG.md', '03-PROJECT-MEMORY/PROPOSALS.md', '04-CHECKS/EXAMPLES.md', '01-MY-IDEA/IDEA.md'))
HISTORY = K + '.founderloop/events.jsonl'
FOUNDER = (IDEA, K + '01-MY-IDEA/FEEDBACK.md')
NOTES = (K, '.github/', '.cursor/', '.product-framework/', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'MY-NOTEBOOK.html', 'MY-PRODUCT.html')


def git(*a):
    return sp.run(['git', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')


def at(ref, path):
    t = git('show', f'{ref}:{path}')
    return t.stdout if t.returncode == 0 else ''


def rows(text):
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]
        if re.fullmatch(r'(P|EX)-\d+', cells[0] if cells else ''):
            out[cells[0]] = cells
    return out


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else 'HEAD~1'
    if git('cat-file', '-e', base + '^{commit}').returncode:
        sys.exit(f'Cannot find the starting commit {base}. Fetch the full history first.')
    changed = [l.split('\t') for l in git('diff', '--name-status', '--no-renames', base, 'HEAD').stdout.splitlines() if l]
    paths = [p for _, p in changed]
    code = [p for p in paths if not p.startswith(NOTES) and not p.endswith('.md')]
    stop, check, fine = [], [], []

    if code and LOG not in paths and HISTORY not in paths:
        stop.append(f'{len(code)} code file(s) changed, but no handoff note was written. '
                    'Ask your AI to add its entry to the handoff log and explain what it changed.')
    elif code:
        fine.append('The change comes with a handoff note.')

    if code and LOG in paths:
        added = [l[1:] for l in git('diff', '--ignore-cr-at-eol', base, 'HEAD', '--', LOG).stdout.splitlines() if l.startswith('+') and not l.startswith('+++')]
        said = {m.lstrip('./') for l in added for m in re.findall(r'`([^`\s]+)`', l) if '/' in m or '.' in m}
        real = {p for p in code if not re.search(r'(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|Cargo\.lock|uv\.lock)$', p)}
        every = set(paths)
        if not said:
            stop.append('The handoff note does not say where the changes are. Ask your AI to list each file it changed under "Where".')
        else:
            for p in sorted(said - every):
                stop.append(f'The handoff note says `{p}` was changed, but that file did not change.')
            quiet = sorted(real - said)
            if quiet:
                stop.append('These files changed but the handoff note does not mention them: ' + ', '.join(f'`{p}`' for p in quiet) + '. Ask your AI what it did there.')
            if not (said - every) and not quiet:
                fine.append('Every changed file is named in the handoff note, and every named file really changed.')

    now = at('HEAD', 'AGENTS.md')
    if 'FounderLoop:start' in at(base, 'AGENTS.md') and 'FounderLoop:start' not in now:
        stop.append('The FounderLoop rules were removed from AGENTS.md. Your AI must not remove its own rules.')

    old, new = rows(at(base, PROPOSALS)), rows(at('HEAD', PROPOSALS))
    for pid, cells in new.items():
        status = cells[5].lower() if len(cells) > 5 else ''
        before = old[pid][5].lower() if pid in old and len(old[pid]) > 5 else ''
        if status == 'done' and before not in ('approved', 'done'):
            stop.append(f'Proposal {pid} is marked done, but you never approved it.')
        elif status == 'approved' and before != 'approved':
            check.append(f'Proposal {pid} ("{cells[1]}") became approved in this change. Make sure that was you.')

    mine = [p for s, p in changed if p in FOUNDER and s != 'A']
    for p in mine:
        removed = [l[1:].strip() for l in git('diff', '--ignore-cr-at-eol', base, 'HEAD', '--', p).stdout.splitlines() if l.startswith('-') and not l.startswith('---') and l[1:].strip()]
        if removed:
            check.append(f'{len(removed)} line(s) of your own notes in {p} were removed or reworded. If you did not do that, ask for them back.')

    untried = [i for i, c in rows(at('HEAD', EXAMPLES)).items() if len(c) > 4 and not c[1].lower().startswith('example:') and c[4].lower() in ('', 'not tried yet', 'should work')]
    if code and untried:
        check.append('These examples have no real result yet: ' + ', '.join(untried) + '. Ask your AI to try them.')
    if code and not rows(at('HEAD', EXAMPLES)) and not os.path.exists(K + '04-CHECKS/requirements.json'):
        check.append('There are no examples to check this change against.')

    title = 'Needs fixing before you accept this change' if stop else 'Nothing blocks this change' + (', but please look at the notes below' if check else '')
    report = ['## FounderLoop plan check', '', '**' + title + '**', '']
    for heading, items in (('Must fix', stop), ('Please check', check), ('Looks fine', fine)):
        if items:
            report += ['### ' + heading, *['- ' + i for i in items], '']
    report.append(f'Compared {len(paths)} changed file(s) with your notebook. This check reads notes and file names. It does not prove the code works.')
    text = '\n'.join(report) + '\n'
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(text)
    sys.exit(1 if stop else 0)


if __name__ == '__main__':
    main()
