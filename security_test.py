"""Run against disposable local repositories using synthetic data."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

kit = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    root = Path(td).resolve()
    def run(*args):
        return sp.run(args, cwd=root, text=True, capture_output=True)
    def stage(name, value):
        (root/name).write_bytes(value)
        run("git", "add", "-f", "--", name).check_returncode()
    secret = b"ghp_" + b"X"*36
    def expect(code, note):
        result = run(sys.executable, "-I", kit/"Template/.product-framework/security.py")
        assert result.returncode == code and note in result.stdout, result
        assert secret.decode() not in result.stdout + result.stderr
        print("PASS", note)
    expect(2, "INCOMPLETE")
    run("git", "init", "-q").check_returncode()
    expect(2, "No regular files")
    stage(".env.example", b"TOKEN=")
    expect(0, "No listed patterns")
    stage(".env.example", secret)
    (root/".env.example").write_bytes(b"clean")
    expect(1, "GitHub token")
    stage(".env.example", b"-----BEGIN " + b"RSA PRIVATE KEY-----")
    expect(1, "private key")
    stage(".env.example", b"safe")
    stage(".env.production", b"safe")
    expect(1, "sensitive filename")
    stage("large", bytes(8388609))
    expect(2, "over 8 MiB")
    run("git", "rm", "-f", "large").check_returncode()
    def commit():
        run("git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
            "commit", "-qm", "fixture").check_returncode()
    commit()
    install = (sys.executable, "-I", kit/"install.py", root)
    blocked = run(*install)
    assert blocked.returncode and "No files copied" in blocked.stderr, blocked
    assert not (root/".product-framework").exists()
    print("PASS setup stopped before copying")
    run("git", "rm", "-f", ".env.production").check_returncode()
    commit()
    run(*install).check_returncode()
    assert (root/".github/workflows/founderloop-security.yml").is_file()
    print("PASS clean installation")
