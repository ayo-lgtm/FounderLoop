import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name("verify.py")


class Verification(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "--allow-empty", "-qm", "fixture")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root).decode().strip()

    def check(self, code, expected, run=True, pin=None):
        raw = json.dumps({"first": [sys.executable, "-c", code],
                          "second": [sys.executable, "-c", "pass"]}).encode()
        profile = self.root / ".git" / "checks.json"
        profile.write_bytes(raw)
        cmd = [sys.executable, "-I", str(SCRIPT), str(profile)]
        if run:
            cmd += ["--run", pin or hashlib.sha256(raw).hexdigest()]
        result = subprocess.run(cmd, cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertNotIn("PRIVATE", result.stdout)
        report = json.loads(result.stdout)
        self.assertFalse(report["approved"])
        return report

    def test_preview(self):
        self.assertEqual(self.check("exit(1)", 2, False)["status"], "preview")

    def test_changed_profile(self):
        self.assertEqual(self.check("pass", 2, pin="a"*64)["status"], "profile mismatch")

    def test_pass(self):
        r = self.check("print('PRIVATE')", 0)
        self.assertEqual(r["commit"], self.git("rev-parse", "HEAD"))
        self.assertEqual(r["checks"], {"first": 0, "second": 0})

    def test_fail(self):
        self.assertEqual(self.check("exit(7)", 1)["checks"], {"first": 7, "second": None})

    def test_dirty(self):
        (self.root / "dirty").touch()
        self.assertEqual(self.check("pass", 2)["status"], "dirty")

    def test_commit_change(self):
        code = """import subprocess
subprocess.check_call(['git','-c','user.name=Test','-c','user.email=test@example.invalid',
                       'commit','--allow-empty','-qm','replacement'])"""
        self.assertEqual(self.check(code, 2)["status"], "stale")

    def test_invalid(self):
        self.assertEqual(self.check("", 2)["status"], "invalid command")

    def test_mutation(self):
        r = self.check("open('unexpected','w').close()", 2)
        self.assertEqual(r["status"], "stale")
        self.assertIsNone(r["checks"]["second"])


if __name__ == "__main__":
    unittest.main()
