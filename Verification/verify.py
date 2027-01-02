"""Run reviewed local checks against a clean Git commit. No installer or agent required."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timezone


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL).strip()


def dirty():
    return bool(git("status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"))


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate check")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--run", metavar="REVIEWED_SHA256")
    args = parser.parse_args()
    report = {"approved": False, "checks": {}, "commit": None}

    def finish(status, code=2):
        report.update(status=status, finished=datetime.now(timezone.utc).isoformat())
        print(json.dumps(report, indent=2))
        return code

    try:
        raw = args.profile.read_bytes()
        profile = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(profile, dict) or not 1 <= len(profile) <= 20:
            return finish("invalid profile")
        for name, cmd in profile.items():
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name) or not isinstance(cmd, list):
                return finish("invalid profile")
            if not cmd or not all(isinstance(x, str) and x and "\0" not in x for x in cmd):
                return finish("invalid command")
            report["checks"][name] = None
        report["profile_sha256"] = hashlib.sha256(raw).hexdigest()
        if args.run is None:
            return finish("preview")
        if args.run != report["profile_sha256"]:
            return finish("profile mismatch")
        if git("rev-parse", "--show-prefix") or git("rev-parse", "--is-inside-work-tree") != b"true":
            return finish("run from project root")
        head = git("rev-parse", "--verify", "HEAD")
        report["commit"] = head.decode("ascii")
        if dirty():
            return finish("dirty")
        for name, cmd in profile.items():
            result = subprocess.run(cmd, shell=False, timeout=300,
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
            report["checks"][name] = result.returncode
            if git("rev-parse", "HEAD") != head or dirty():
                return finish("stale")
            if result.returncode:
                return finish("failed", 1)
        return finish("checks exited zero", 0)
    except subprocess.TimeoutExpired:
        return finish("timeout")
    except (ValueError, OSError, subprocess.CalledProcessError):
        return finish("invalid input or unavailable tool")


if __name__ == "__main__":
    sys.exit(main())
