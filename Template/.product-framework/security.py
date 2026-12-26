"""Check the Git index only. Never read working files or print matched content."""
import os
import re
import subprocess as sp
import sys

LIMIT = 8 * 1024 * 1024
PATTERNS = {
    "private key": rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----",
    "AWS access ID": rb"(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "GitHub token": rb"(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "live payment key": rb"(?:sk|rk)_live_[a-zA-Z0-9]{16,}",
    "OpenAI-style key": rb"sk-(?:proj-)?[a-zA-Z0-9_-]{32,}",
}

def git(*args):
    return sp.check_output(["git", "--no-replace-objects", *args], stderr=sp.DEVNULL,
                           env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})

def review():
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError
    entries = git("ls-files", "--stage", "-z").split(b"\0")
    findings = incomplete = checked = 0
    for number, record in enumerate(entries[:-1], 1):
        meta, path = record.split(b"\t", 1)
        mode, oid, stage = meta.decode("ascii").split()
        name = path.rsplit(b"/", 1)[-1].lower()
        # Ordinals keep potentially sensitive filenames out of shared logs.
        label = f"Index entry {number}"
        if (name in (b".env", b".netrc", b"id_rsa", b"id_ed25519")
                or name.startswith(b".env.") and name not in
                (b".env.example", b".env.sample", b".env.template")
                or name.endswith((b".p12", b".pfx", b".key"))):
            print(label, "· sensitive filename")
            findings += 1
        if stage != "0" or mode not in ("100644", "100755"):
            print(label, "· unresolved or non-regular entry")
            incomplete += 1
            continue
        if int(git("cat-file", "-s", oid)) > LIMIT:
            print(label, "· over 8 MiB")
            incomplete += 1
            continue
        data = git("cat-file", "blob", oid)
        if data.startswith(b"version https://git-lfs.github.com/spec/v1"):
            print(label, "· LFS pointer only")
            incomplete += 1
            continue
        checked += 1
        for rule, pattern in PATTERNS.items():
            if re.search(pattern, data):
                print(label, "·", rule)
                findings += 1
    if not checked:
        print("No regular files checked.")
        incomplete += 1
    print(f"{checked} files checked · {findings} alerts · {incomplete} coverage gaps")
    if incomplete:
        print("INCOMPLETE · Resolve coverage gaps before review.")
        return 2
    if findings:
        print("HOLD · Inspect flagged entries privately before sharing.")
        return 1
    print("No listed patterns found. Human review still required.")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(review())
    except (OSError, ValueError, sp.SubprocessError):
        print("INCOMPLETE · Check Git and run from the project root.")
        sys.exit(2)
