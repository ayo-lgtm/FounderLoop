# Optional local verification for agents and people

Use this from a trusted copy of the kit outside your project. Requires Python 3.10+ and Git on a Unix-like system. No hooks, new accounts or changes to the notebook installer. Inspired by [ECC verification-loop](https://github.com/affaan-m/ECC/tree/fabe4001e3bbba12c6af52607862462c5c40938d/skills/verification-loop). No ECC installation required.

1. Read the project instructions, decision history and latest handoff. Write down what a user should be able to do and a case that should be refused. Choose the smallest set of checks that covers both.
2. Review the commands, the scripts they invoke and all lifecycle steps. Builds can migrate databases. Use an isolated clean checkout, synthetic data, no credentials and blocked network. This tool runs arbitrary programs with your permissions and environment. It provides no sandbox. Never run profiles from unknown sources.
3. Put your own JSON file outside the checkout. For example, for a project with these reviewed npm scripts, use `{"types":["npm","run","typecheck"],"tests":["npm","test"]}`. Use unique, non-sensitive check names. Use a test command that fails if it finds zero tests.
4. From the Git project root preview with `python3 -I /path/to/Verification/verify.py /path/to/checks.json`. Review the file itself before accepting its hash. Preview parses the file and prints names and a digest, without executing checks. Exit 2 is intentional.
5. When authorized, repeat with `--run REVIEWED_SHA256` using the digest you reviewed. Save output outside Git. The digest detects profile changes only. Independently confirm the project commit and dependencies.

## Interpret the output

Exit 0 means every process exited zero. Exit 1 means a nonzero check. Exit 2 covers preview, invalid input, missing tools, timeout, dirty files or a changed working tree or HEAD. Null means no exit result. Execution stops on the first problem. Up to 20 checks, five minutes per direct process. Use external isolation for child processes. Git ignores some files and cannot detect changes reverted between checks.

No command output is included. Inspect test counts and detailed results separately in the isolated environment. Record the commit, checks, missing coverage and next step in the existing handoff. Do not replace the Pro verifier or use this editable report as independent approval. A second person should reproduce the check on the same revision before relying on it. Discard old results whenever the commit changes.

Run `python3 -I Verification/test_verify.py` from the kit root for disposable fixture tests. To stop using the tool, omit the command. No background service persists.
