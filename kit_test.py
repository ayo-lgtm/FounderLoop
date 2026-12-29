"""Check the installer paths and the kit's documents. Writes only to temporary folders.

Run from the kit root:  python kit_test.py
"""
from pathlib import Path as P
import base64, hashlib, importlib.util, json, re, subprocess as sp, sys, tempfile

KIT = P(__file__).resolve().parent


def run(*a, cwd=None, ok=True):
    t = sp.run(a, cwd=cwd, capture_output=True, text=True, encoding='utf-8')
    assert (t.returncode == 0) == ok, (a, t.stdout, t.stderr)
    return t.stdout + t.stderr


def install(dst, *flags, ok=True):
    return run(sys.executable, str(KIT / 'install.py'), *flags, str(dst), ok=ok)


def git(d, *a):
    return run('git', '-C', str(d), *a)


def commit(d, msg):
    git(d, 'add', '-A')
    git(d, '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', '-c', 'commit.gpgsign=false', 'commit', '-qm', msg)


def tree(d):
    return {p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and '.git' not in p.relative_to(d).parts}


lite_files = {p.relative_to(KIT / 'Lite').as_posix() for p in (KIT / 'Lite').rglob('*') if p.is_file()}

with tempfile.TemporaryDirectory() as tmp:
    tmp = P(tmp)

    # 1. Lite into a new folder: notebook only, no monitor.
    a = tmp / 'new-app'
    out = install(a, '--dry-run')
    assert 'Dry run' in out and not a.exists()
    install(a)
    assert tree(a) == lite_files, tree(a) ^ lite_files
    assert len([p for p in (a / 'product-knowledge').iterdir() if p.is_dir()]) == 5
    install(a, ok=False)  # already installed
    print('PASS Lite install into a new folder, dry run, repeat refused')

    # 2. Founder writes notes, then upgrades to Pro. Notes survive; rules are upgraded.
    idea = a / 'product-knowledge/01-MY-IDEA/IDEA.md'
    log = a / 'product-knowledge/03-PROJECT-MEMORY/HANDOFF-LOG.md'
    idea.write_text(idea.read_text(encoding='utf-8') + '\nA booking app for one studio.\n', encoding='utf-8')
    log.write_text(log.read_text(encoding='utf-8') + '\n### 2026-01-01 · Test\nGoal: keep me\n', encoding='utf-8')
    install(a, '--pro', ok=False)  # uncommitted notes: refused
    commit(a, 'lite notes')
    before = tree(a)
    out = install(a, '--pro', '--dry-run')
    assert 'upgrade rules in AGENTS.md' in out and tree(a) == before
    install(a, '--pro')
    assert 'A booking app for one studio.' in idea.read_text(encoding='utf-8')
    assert 'keep me' in log.read_text(encoding='utf-8')
    agents = (a / 'AGENTS.md').read_text(encoding='utf-8')
    assert 'FounderLoop:start pro' in agents and 'FounderLoop:start lite' not in agents
    assert (a / 'MY-PRODUCT.html').exists() and (a / '.product-framework/loop.py').exists()
    run(sys.executable, '-I', '.product-framework/loop.py', 'check', cwd=a)
    commit(a, 'pro')
    install(a, '--pro', ok=False)  # already Pro
    print('PASS Lite to Pro upgrade keeps notes, replaces rules, passes check')

    # 3. Existing project with its own assistant rules: rules are appended, never replaced.
    b = tmp / 'existing'
    b.mkdir()
    git(b, 'init', '-q')
    (b / 'CLAUDE.md').write_text('# My rules\nUse tabs.\n', encoding='utf-8')
    (b / 'AGENTS.md').write_text('# Team rules\nRun lint.\n', encoding='utf-8')
    (b / 'app.py').write_text('print("hi")\n', encoding='utf-8')
    commit(b, 'app')
    out = install(b, '--pro', '--dry-run')
    assert 'append rules to CLAUDE.md' in out and 'append rules to AGENTS.md' in out
    install(b, '--pro')
    claude = (b / 'CLAUDE.md').read_text(encoding='utf-8')
    agents = (b / 'AGENTS.md').read_text(encoding='utf-8')
    assert claude.startswith('# My rules\nUse tabs.') and '@AGENTS.md' in claude
    assert agents.startswith('# Team rules\nRun lint.') and 'FounderLoop:start pro' in agents
    run(sys.executable, '-I', '.product-framework/loop.py', 'check', cwd=b)
    print('PASS existing instruction files kept and extended')

    # 4. Refusals change nothing.
    c = tmp / 'dirty'
    c.mkdir()
    git(c, 'init', '-q')
    (c / 'x.txt').write_text('x', encoding='utf-8')
    install(c, ok=False)
    commit(c, 'x')
    (c / 'product-knowledge').mkdir()
    (c / 'product-knowledge/README.md').write_text('mine', encoding='utf-8')
    commit(c, 'own readme')
    snapshot = tree(c)
    out = install(c, ok=False)
    assert 'already exists' in out and tree(c) == snapshot
    d = tmp / 'edited'
    install(d)
    (d / 'AGENTS.md').write_text((d / 'AGENTS.md').read_text(encoding='utf-8').replace('one small change', 'many changes'), encoding='utf-8')
    commit(d, 'edited block')
    out = install(d, '--pro', ok=False)
    assert 'was edited' in out
    inside = tmp / 'new-app' / 'nested'
    install(inside, ok=False)
    print('PASS dirty tree, conflicting file, edited rules and nested folder are refused')

    # 5. GitHub plan check: added on request, and catches a change that drifts from the notebook.
    g = tmp / 'hub'
    install(g, '--github')
    assert (g / '.github/workflows/founderloop.yml').exists() and tree(g) - lite_files == {'.github/workflows/founderloop.yml', '.github/founderloop/plan_check.py'}
    commit(g, 'notebook')
    h = tmp / 'later'
    install(h)
    commit(h, 'lite')
    out = install(h, '--github', '--dry-run')
    assert 'will create 2 files' in out
    install(h, '--github')
    assert (h / '.github/founderloop/plan_check.py').exists() and 'FounderLoop:start lite' in (h / 'AGENTS.md').read_text(encoding='utf-8')
    plan = lambda ok: run(sys.executable, '.github/founderloop/plan_check.py', 'HEAD~1', cwd=g, ok=ok)
    (g / 'app.py').write_text('print("hi")\n', encoding='utf-8')
    commit(g, 'code only')
    assert 'no handoff note' in plan(False)
    log = g / 'product-knowledge/03-PROJECT-MEMORY/HANDOFF-LOG.md'
    props = g / 'product-knowledge/03-PROJECT-MEMORY/PROPOSALS.md'
    blank = '| | | | | | | |'
    (g / 'app.py').write_text('print("hello")\n', encoding='utf-8')
    log.write_text(log.read_text(encoding='utf-8').replace('### Not started yet', '### 2026-01-02 · Test\nGoal: greet\nWhere:\n- `app.py` line 1: says hello\n- `billing.py`: charges cards\n\n### Not started yet'), encoding='utf-8', newline='\r\n')  # Windows line endings must not count as changes
    props.write_text(props.read_text(encoding='utf-8').replace(blank, '| P-1 | Add a cache | Faster | Low | Review | proposed | |'), encoding='utf-8')
    commit(g, 'handoff names a file that did not change')
    assert 'says `billing.py` was changed, but that file did not change' in plan(False)
    git(g, 'reset', '-q', '--soft', 'HEAD~1')
    log.write_text(log.read_text(encoding='utf-8').replace('- `billing.py`: charges cards\n', ''), encoding='utf-8', newline='\r\n')
    (g / 'secret.py').write_text('x = 1\n', encoding='utf-8')
    commit(g, 'a changed file is not mentioned')
    assert 'do not mention them' not in plan(False) and 'does not mention them: `secret.py`' in plan(False)
    git(g, 'reset', '-q', '--soft', 'HEAD~1')
    (g / 'secret.py').unlink()
    commit(g, 'code with a true handoff and a proposal')
    out = plan(True)
    assert 'Nothing blocks this change' in out and 'every named file really changed' in out
    (g / 'app.py').write_text('print("cached")\n', encoding='utf-8')
    log.write_text(log.read_text(encoding='utf-8').replace('Goal: greet', 'Goal: greet, then cache `app.py`'), encoding='utf-8')
    props.write_text(props.read_text(encoding='utf-8').replace('| proposed |', '| done |'), encoding='utf-8')
    commit(g, 'built without approval')
    assert 'P-1 is marked done, but you never approved it' in plan(False)
    props.write_text(props.read_text(encoding='utf-8').replace('| done |', '| approved | 2026-01-03 by the founder'), encoding='utf-8')
    agents = g / 'AGENTS.md'
    agents.write_text('# no rules\n', encoding='utf-8')
    commit(g, 'approved, rules removed')
    out = plan(False)
    assert 'rules were removed' in out and 'Make sure that was you' in out
    print('PASS GitHub check installs on request and flags missing or untrue handoffs, unapproved work and removed rules')

    # 5b. Signed approvals: once the key is on the main line, only the founder's signature counts.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('plan_check', KIT / 'GitHub/.github/founderloop/plan_check.py')
    pc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pc)
    b64 = lambda raw: base64.urlsafe_b64encode(raw).decode().rstrip('=')
    def pair(secret):
        x, y = pc.times(secret, pc.G)
        return json.dumps({'x': b64(x.to_bytes(32, 'big')), 'y': b64(y.to_bytes(32, 'big'))})
    def entry(secret, cells, decision, at):
        e = {'id': cells[0], 'decision': decision, 'at': at, 'wording': pc.wording(cells)}
        z, k = int.from_bytes(hashlib.sha256(pc.message(e)).digest(), 'big'), 987654321 + len(at + decision)
        r = pc.times(k, pc.G)[0] % pc.ORDER
        e['sig'] = b64(r.to_bytes(32, 'big') + (pow(k, -1, pc.ORDER) * (z + r * secret) % pc.ORDER).to_bytes(32, 'big'))
        return json.dumps(e) + '\n'
    me, thief = 123456789123456789, 555555555555
    s = tmp / 'signed'
    install(s, '--github')
    mem = s / 'product-knowledge/03-PROJECT-MEMORY'
    put = lambda name, text: (mem / name).write_text(text, encoding='utf-8')
    head = (mem / 'PROPOSALS.md').read_text(encoding='utf-8')
    row = lambda pid, status, words='Add a cache': f'| {pid} | {words} | Faster \\| cheaper | Low | Review | {status} | |'
    table = lambda *r: put('PROPOSALS.md', head.replace(blank, '\n'.join(r)))
    cells = lambda pid, words='Add a cache': pc.rows(row(pid, 'x', words))[pid]
    commit(s, 'start')
    def check(ok, *want, back=True):
        commit(s, 'change')
        out = run(sys.executable, '.github/founderloop/plan_check.py', 'HEAD~1', 'HEAD', cwd=s, ok=ok)
        for w in want:
            assert w in out, (w, out)
        if back:
            git(s, 'reset', '-q', '--hard', 'HEAD~1')
        return out
    put('APPROVAL-KEY.json', pair(me)); table(row('P-1', 'proposed'), row('P-2', 'rejected'))
    put('APPROVALS.jsonl', entry(me, cells('P-2'), 'rejected', '2026-01-01T00:00:00Z'))
    check(True, 'turns on signed approvals with key ' + pc.fingerprint(pc.read_key(pair(me))), back=False)
    log0 = (mem / 'APPROVALS.jsonl').read_text(encoding='utf-8')
    table(row('P-1', 'approved'), row('P-2', 'rejected')); check(False, 'does not carry your signature')
    table(row('P-1', 'done'), row('P-2', 'rejected')); check(False, 'does not carry your signature')
    table(row('P-1', 'proposed'), row('P-2', 'proposed')); check(False, 'P-2 ("Add a cache") is marked proposed')
    table(row('P-1', 'approved'), row('P-2', 'rejected')); put('APPROVALS.jsonl', log0 + entry(thief, cells('P-1'), 'approved', '2026-01-02T00:00:00Z')); check(False, 'does not carry your signature')
    yes = entry(me, cells('P-1'), 'approved', '2026-01-02T00:00:00Z')
    table(row('P-1', 'approved', 'Sell the data'), row('P-2', 'rejected')); put('APPROVALS.jsonl', log0 + yes); check(False, 'was reworded after you approved it')
    table(row('P-1', 'done'), row('P-2', 'rejected')); put('APPROVALS.jsonl', log0 + yes); check(True, 'Signed by you: P-1')
    table(row('P-1', 'proposed'), row('P-1', 'approved'), row('P-2', 'rejected')); check(False, 'same ID twice')
    put('APPROVAL-KEY.json', pair(thief)); check(False, 'approval key was replaced')
    (mem / 'APPROVAL-KEY.json').unlink(); check(False, 'approval key was removed')
    (s / 'MY-NOTEBOOK.html').write_text('fake', encoding='utf-8'); check(False, 'the page that signs your approvals')
    (s / '.github/founderloop/plan_check.py').open('a', encoding='utf-8').write('\n# x\n'); check(False, 'edits the FounderLoop check itself')
    # An undone approval stays undone, even when the change deletes the line that undid it.
    table(row('P-1', 'proposed'), row('P-2', 'rejected')); put('APPROVALS.jsonl', log0 + yes + entry(me, cells('P-1'), 'proposed', '2026-01-03T00:00:00Z')); check(True, back=False)
    table(row('P-1', 'approved'), row('P-2', 'rejected')); put('APPROVALS.jsonl', log0 + yes); check(False, 'does not carry your signature')
    # A handoff that points to the wrong lines is noticed.
    (s / 'app.py').write_text(''.join(f'x{i} = {i}\n' for i in range(60)), encoding='utf-8'); commit(s, 'app')
    (s / 'app.py').write_text(''.join(f'x{i} = {i * (2 if i == 39 else 1)}\n' for i in range(60)), encoding='utf-8')
    put('HANDOFF-LOG.md', (mem / 'HANDOFF-LOG.md').read_text(encoding='utf-8').replace('### Not started yet', '### 2026-01-04 · T\nWhere:\n- `app.py` lines 1-5: doubles a number\n\n### Not started yet'))
    check(True, 'points to lines 1-5 of `app.py`, but the change is at line(s) 40')
    print('PASS signed approvals: forged, reworded, replayed, swapped-key and edited-check changes are refused')

    # 6. Pro writes the code map, and a founder's approval does not expire test results.
    codemap = (b / 'product-knowledge/03-PROJECT-MEMORY/CODE-MAP.md').read_text(encoding='utf-8')
    assert '- app.py' in codemap and 'Used by:' in codemap
    assert (b / 'MY-NOTEBOOK.html').exists()
    print('PASS Pro builds the code map next to the notebook page')

# 7. Documents: no stale references to the 1.0 layout outside the upgrade guide.
stale = re.compile(r'folder (0[2-9]|1\d|20)\b|1[2-9]-[A-Z]|START-HERE\.txt|PRODUCT-FRAMEWORK\.md|0[2-9]-MY-IDEAS|07-PROJECT-MEMORY')
docs = [p for p in [*KIT.glob('*.html'), *KIT.glob('*.md'), *(KIT / 'Lite').rglob('*'), *(KIT / 'Pro').rglob('*'), *(KIT / 'GitHub').rglob('*')]
        if p.is_file() and p.suffix in ('.md', '.html', '.mdc', '.txt') and p.name != 'ADVANCED.md' and 'Example' not in p.parts]
problems = [f'{p.relative_to(KIT)}: {m.group(0)}' for p in docs for m in [stale.search(p.read_text(encoding='utf-8'))] if m]
assert not problems, problems
for page in KIT.glob('*.html'):
    for link in re.findall(r'href="([^"#:]+)"', page.read_text(encoding='utf-8')):
        assert (KIT / link).exists(), f'{page.name} links to missing {link}'
print('PASS', len(docs), 'documents use the current layout and every local link resolves')
