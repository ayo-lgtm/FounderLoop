"""FounderLoop plan check. Compares a change with the founder's notebook.

    python .github/founderloop/plan_check.py BASE_COMMIT [CHANGED_COMMIT]

Prints a plain-language report (also to the GitHub summary when available) and
exits 1 when something must be fixed before the change is accepted. It only reads
files through Git and never runs anything from the change it is checking.
"""
import base64, hashlib, json, os, re, subprocess as sp, sys

K = 'product-knowledge/'
LOG, PROPOSALS, EXAMPLES, IDEA = (K + p for p in ('03-PROJECT-MEMORY/HANDOFF-LOG.md', '03-PROJECT-MEMORY/PROPOSALS.md', '04-CHECKS/EXAMPLES.md', '01-MY-IDEA/IDEA.md'))
KEY, APPROVALS = (K + '03-PROJECT-MEMORY/' + n for n in ('APPROVAL-KEY.json', 'APPROVALS.jsonl'))
CHECKER = ('.github/founderloop/plan_check.py', '.github/workflows/founderloop.yml')
HISTORY = K + '.founderloop/events.jsonl'
FOUNDER = (IDEA, K + '01-MY-IDEA/FEEDBACK.md')
NOTES = (K, '.github/', '.cursor/', '.product-framework/', 'AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'MY-NOTEBOOK.html', 'MY-PRODUCT.html')


def git(*a):
    return sp.run(['git', *a], capture_output=True, text=True, encoding='utf-8', errors='replace')


def at(ref, path):
    t = git('show', f'{ref}:{path}')
    return t.stdout if t.returncode == 0 else ''


def cells_of(line):
    line = re.sub(r'^\||\|$', '', line.strip())
    return [c.strip().replace('\\|', '|').replace('<br>', '\n') for c in re.split(r'(?<!\\)\|', line)]


def rows(text):
    out = {}
    for line in text.splitlines():
        cells = cells_of(line)
        if line.strip().startswith('|') and re.fullmatch(r'(P|EX)-\d+', cells[0]):
            out[cells[0]] = cells
    return out


# ---------- the founder's signature (ECDSA, curve P-256, SHA-256), checked without extra packages ----------
P256 = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
ORDER = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def add(p, q):
    if p is None or q is None:
        return q if p is None else p
    if p[0] == q[0] and (p[1] + q[1]) % P256 == 0:
        return None
    m = (3 * p[0] * p[0] - 3) * pow(2 * p[1], -1, P256) if p == q else (q[1] - p[1]) * pow(q[0] - p[0], -1, P256)
    x = (m * m - p[0] - q[0]) % P256
    return x, (m * (p[0] - x) - p[1]) % P256


def times(k, p):
    out = None
    while k:
        if k & 1:
            out = add(out, p)
        p, k = add(p, p), k >> 1
    return out


def unb64(text):
    return base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def read_key(text):
    """The public key as a point on the curve, or None when the file is missing or damaged."""
    try:
        k = json.loads(text)
        x, y = (int.from_bytes(unb64(k[n]), 'big') for n in 'xy')
    except (ValueError, KeyError, TypeError):
        return None
    return (x, y) if x < P256 and y < P256 and (y * y - x ** 3 + 3 * x - B) % P256 == 0 else None


def fingerprint(key):
    h = hashlib.sha256(b''.join(n.to_bytes(32, 'big') for n in key)).hexdigest()[:12].upper()
    return '-'.join(h[i:i + 4] for i in (0, 4, 8))


def wording(cells):
    """A short code for exactly what was approved. Any change to the words changes it."""
    return hashlib.sha256('\x1f'.join(re.sub(r'[ \t\r\n]+', ' ', c).strip(' ') for c in cells[:5]).encode()).hexdigest()


def message(e):
    return '\n'.join(['founderloop-approval-v1', e['id'], e['decision'], e['at'], e['wording']]).encode()


def signed_by(key, e):
    try:
        raw = unb64(e['sig'])
        r, s = int.from_bytes(raw[:32], 'big'), int.from_bytes(raw[32:], 'big')
        if len(raw) != 64 or not 0 < r < ORDER or not 0 < s < ORDER:
            return False
        z, w = int.from_bytes(hashlib.sha256(message(e)).digest(), 'big'), pow(s, -1, ORDER)
        point = add(times(z * w % ORDER, G), times(r * w % ORDER, key))
        return point is not None and point[0] % ORDER == r
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def decisions(key, *logs):
    """The founder's latest signed decision for each proposal. Unsigned or forged lines are ignored."""
    out = {}
    for line in {l.strip() for text in logs for l in text.splitlines() if l.strip()}:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and signed_by(key, e) and (e['id'] not in out or e['at'] > out[e['id']]['at']):
            out[e['id']] = e
    return out


def changed_lines(base, head, path):
    out = []
    for m in re.finditer(r'^@@ -\S+ \+(\d+)(?:,(\d+))? @@', git('diff', '-U0', '--no-ext-diff', '--no-textconv', base, head, '--', path).stdout, re.M):
        start, n = int(m[1]), int(m[2] or 1)
        out.append((start, start + max(n, 1) - 1))
    return out


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors='replace')
    main_line = sys.argv[1] if len(sys.argv) > 1 else 'HEAD~1'
    head = sys.argv[2] if len(sys.argv) > 2 else 'HEAD'
    for c in (main_line, head):
        if git('cat-file', '-e', c + '^{commit}').returncode:
            sys.exit(f'Cannot find the commit {c}. Fetch the full history first.')
    # Compare with the point where the change started. Trust (the key) always comes from the main line itself.
    base = git('merge-base', main_line, head).stdout.strip() or main_line
    changed = [l.split('\t') for l in git('diff', '--no-ext-diff', '--name-status', '--no-renames', base, head).stdout.splitlines() if l]
    paths = [p for _, p in changed]
    code = [p for p in paths if not p.startswith(NOTES) and not p.endswith('.md')]
    stop, check, fine = [], [], []

    if code and LOG not in paths and HISTORY not in paths:
        stop.append(f'{len(code)} code file(s) changed, but no handoff note was written. '
                    'Ask your AI to add its entry to the handoff log and explain what it changed.')
    elif code:
        fine.append('The change comes with a handoff note.')

    if code and LOG in paths:
        added = [l[1:] for l in git('diff', '--no-ext-diff', '--no-textconv', '--ignore-cr-at-eol', base, head, '--', LOG).stdout.splitlines() if l.startswith('+') and not l.startswith('+++')]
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
            for l in added:
                m = re.search(r'`([^`\s]+)`\s*,?\s*lines?\s*(\d+)(?:\s*[-–]\s*(\d+))?', l)
                path = m[1].lstrip('./') if m else ''
                spans = changed_lines(base, head, path) if path in real else []
                a, b = (int(m[2]), int(m[3] or m[2])) if spans else (0, 0)
                if spans and not any(x <= b + 3 and y >= a - 3 for x, y in spans):
                    where = ', '.join(f'{x}-{y}' if y > x else str(x) for x, y in spans[:6])
                    check.append(f'The handoff note points to lines {a}-{b} of `{path}`, but the change is at line(s) {where}. Ask your AI to correct the note.')

    now = at(head, 'AGENTS.md')
    if 'FounderLoop:start' in at(base, 'AGENTS.md') and 'FounderLoop:start' not in now:
        stop.append('The FounderLoop rules were removed from AGENTS.md. Your AI must not remove its own rules.')

    key, new_key = read_key(at(main_line, KEY)), read_key(at(head, KEY))
    if key:
        if new_key is None:
            stop.append('Your approval key was removed or damaged. Ask your AI to put the file back.')
        elif new_key != key:
            stop.append(f'The approval key was replaced (new key: {fingerprint(new_key)}). If you made a new key in MY-NOTEBOOK.html and it shows '
                        'exactly this code, merge this change yourself. If not, reject it: someone else could approve in your name.')
        if any(p == 'MY-NOTEBOOK.html' for p in paths):
            stop.append('MY-NOTEBOOK.html, the page that signs your approvals, was changed. Accept this only if you upgraded FounderLoop yourself.')
    elif new_key:
        check.append(f'This change turns on signed approvals with key {fingerprint(new_key)}. Merge it only if MY-NOTEBOOK.html shows exactly the same code. '
                     'After that, only you can approve proposals.')
    if any(p in CHECKER and s != 'A' for s, p in changed):
        stop.append('This change edits the FounderLoop check itself. Accept it only if you upgraded FounderLoop yourself.')

    text = at(head, PROPOSALS)
    old, new = rows(at(base, PROPOSALS)), rows(text)
    if key:
        ids = [cells_of(l)[0] for l in text.splitlines() if re.match(r'\s*\|\s*P-\d+\s*\|', l)]
        header = next((cells_of(l) for l in text.splitlines() if re.match(r'\s*\|\s*ID\s*\|', l)), [])
        if len(ids) != len(set(ids)) or (ids and (len(header) < 6 or header[5].lower() != 'status')):
            stop.append('The proposals table was rearranged or uses the same ID twice, so approvals cannot be checked. Ask your AI to restore it.')
        said_yes = decisions(key, at(main_line, APPROVALS), at(head, APPROVALS))
    good = []
    for pid, cells in new.items():
        if not pid.startswith('P-'):
            continue
        status = cells[5].lower() if len(cells) > 5 else ''
        before = old[pid][5].lower() if pid in old and len(old[pid]) > 5 else ''
        if not key:
            if status == 'done' and before not in ('approved', 'done'):
                stop.append(f'Proposal {pid} is marked done, but you never approved it.')
            elif status == 'approved' and before != 'approved':
                check.append(f'Proposal {pid} ("{cells[1]}") became approved in this change. Make sure that was you.')
            continue
        if (status == before and wording(cells) == wording(old[pid])) or (status not in ('approved', 'done') and before != 'rejected'):
            continue
        e, need = said_yes.get(pid), 'approved' if status == 'done' else status
        if e and e['decision'] == need and e['wording'] == wording(cells):
            good.append(pid)
        elif e and e['decision'] == need:
            stop.append(f'Proposal {pid} was reworded after you approved it. Read it again in MY-NOTEBOOK.html and approve it there if you still agree.')
        else:
            stop.append(f'Proposal {pid} ("{cells[1]}") is marked {status}, but it does not carry your signature for that. Decide it yourself in MY-NOTEBOOK.html.')
    if good:
        fine.append('Signed by you: ' + ', '.join(good) + '.')

    mine = [p for s, p in changed if p in FOUNDER and s != 'A']
    for p in mine:
        removed = [l[1:].strip() for l in git('diff', '--no-ext-diff', '--no-textconv', '--ignore-cr-at-eol', base, head, '--', p).stdout.splitlines() if l.startswith('-') and not l.startswith('---') and l[1:].strip()]
        if removed:
            check.append(f'{len(removed)} line(s) of your own notes in {p} were removed or reworded. If you did not do that, ask for them back.')

    untried = [i for i, c in rows(at(head, EXAMPLES)).items() if len(c) > 4 and not c[1].lower().startswith('example:') and c[4].lower() in ('', 'not tried yet', 'should work')]
    if code and untried:
        check.append('These examples have no real result yet: ' + ', '.join(untried) + '. Ask your AI to try them.')
    if code and not rows(at(head, EXAMPLES)) and not at(head, K + '04-CHECKS/requirements.json'):
        check.append('There are no examples to check this change against.')

    title = 'Needs fixing before you accept this change' if stop else 'Nothing blocks this change' + (', but please look at the notes below' if check else '')
    report = ['## FounderLoop plan check', '', '**' + title + '**', '']
    for heading, items in (('Must fix', stop), ('Please check', check), ('Looks fine', fine)):
        if items:
            report += ['### ' + heading, *['- ' + i for i in items], '']
    report.append(f'Compared {len(paths)} changed file(s) with your notebook. This check reads notes and file names. It does not prove the code works or that a description is right.')
    text = '\n'.join(report) + '\n'
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as f:
            f.write(text)
    sys.exit(1 if stop else 0)


if __name__ == '__main__':
    main()
