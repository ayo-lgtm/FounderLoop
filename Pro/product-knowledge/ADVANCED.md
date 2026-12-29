# FounderLoop Pro · technical guide (2.0)

This page is for coding assistants, developers and reviewers. Founders do not need to
read it. Plain-language help is in `README.md` in this folder.

## Requirements

- A local project folder that is the root of a Git repository.
- Python 3.10 or newer and Git.
- Node.js only if test drivers are written in JavaScript or TypeScript (22.6+ for TypeScript).
- OpenSSH with `ssh-keygen -Y` only for the optional signed review.

Install from the kit with `python3 install.py --pro /path/to/project` (add `--dry-run`
to preview). The installer refuses to run on a project with uncommitted changes, never
commits, appends FounderLoop rules to existing instruction files instead of replacing
them, and upgrades a Lite installation in place without touching the founder's notes.

## Commands

Run from the project root as `python3 -I .product-framework/loop.py <command>`.

| Command | What it does |
| --- | --- |
| `start` | Refreshes all views and prints the current handoff and feature report. |
| `sync` | Refreshes generated reports once. |
| `on` / `off` | Starts or stops the background monitor. Check `.git/founder-loop/health` for a recent scan time. Restart after a reboot. One monitor per checkout. |
| `watch` | Runs the monitor in the foreground. |
| `save` | Reads the handoff JSON (see `AGENTS.md`) from standard input. |
| `test REQ-1` | Runs each test driver of a requirement and records the comparison. |
| `recall <words>` | Searches requirements, saved handoffs and function names. |
| `impact <paths>` | Estimates which files, requirements and tests a change could affect. |
| `check` | Verifies the history chain, current files and generated views. |
| `review` | Like `check`, but also requires a current handoff and passing tests for every requirement. Prints a review challenge to sign. |
| `gate [BASE_SHA]` | Verifies the detached review signature, optionally against a trusted base commit. |
| `install` | Installs an optional strict pre-commit hook in this checkout (refuses existing hooks). |

Generated files are rebuilt on every sync: `MY-PRODUCT.html`,
`03-PROJECT-MEMORY/SESSION-HANDOFF.md`, `03-PROJECT-MEMORY/CHANGELOG.md`,
`04-CHECKS/RESULTS.md`, `04-CHECKS/OPEN-ISSUES.md`, `04-CHECKS/FEATURE-REPORT.md` and
everything in `.founderloop/`. Edit requirements and source files instead.

## Test drivers and the evidence protocol

See `04-CHECKS/README.md` for the format and examples in Python, JavaScript and TypeScript.

- Drivers are `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.mts` or `.cts` files. Python drivers run
  with the current interpreter; the others run with `node` (TypeScript via
  `--experimental-strip-types`). Each has a 90 second timeout.
- Each driver prints one UTF-8 JSON object, at most 8192 bytes, with distinct case names
  across all drivers of a requirement. Diagnostics go to stderr. A nonzero exit fails the run.
- `expected`, `claims` and the observed object must match exactly, including names and JSON
  types. Any disagreement blocks the review request even if every driver exited successfully.
- Observations are permanent audit data. Use synthetic inputs only. Never copy expected
  values into the output; call the real application functions.
- Drivers are ordinary code with local access. Review them and run them in a disposable
  environment with no production credentials.
- The monitor never runs project tests by itself.

**Explanations.** The dashboard builds sentences from measured cases. A narrow check can
disprove statements like "always returns false" or "never produces null" when a tested case
contradicts them. It cannot prove any statement for all inputs. All other prose stays marked
unverified. `meaning_test.py` exercises this check.

**What expires results.** Any change to a mapped file, any code file, or any framework or
notebook file clears previous test results. Ordinary unmapped Markdown edits keep them. If
Markdown is used as application input, list it in `sources`. Every recorded change requires
a fresh handoff and signature.

## Signed review (optional)

A signature records that someone holding a trusted key checked this exact state. It is
approval, not a guarantee, and any later change invalidates it.

**With a separate reviewer (strongest).** The reviewer keeps a private SSH signing key on a
machine where project code never runs. Keep an allowed-signers file outside the checkout
with one line: `reviewer ssh-ed25519 <public key>`. Set `FOUNDER_SIGNERS` to its absolute
path (default: `.git/founder-loop/allowed_signers`). No keys ship with FounderLoop.

The reviewer works from a clean copy of the proposed commit with an independently stored,
reviewed copy of `loop.py`. Inspect the diff and the founder's requests against the trusted
base, confirm every material change is covered, check that drivers really exercise the
conditions, rerun them in isolation and compare explanations. Record concerns in a handoff
and request corrections. Never sign a stale, incomplete or misleading report.

```
python3 -I /trusted/loop.py review > /trusted/challenge-001
ssh-keygen -Y sign -f /trusted/reviewer_key -n founder-loop /trusted/challenge-001
```

Use a new challenge filename per review and a POSIX shell with byte-preserving redirection.
Return only the `.sig` file as `product-knowledge/.founderloop/review.sig`, commit it with the
candidate and run `gate` again after staging.

**Solo founders.** You can be the reviewer yourself. The protection then comes from keeping
the key where the AI cannot use it:

1. Create the key in a folder outside every project (for example your home folder), and
   never give your coding assistant access to that folder.
2. Before signing, follow chapter 11 of the handbook: try each example yourself, and ask a
   *different* AI in a *new* chat, given only the requirements and the code, to find a case
   that breaks them. Treat that as a second opinion, not as a signature.
3. Sign in your own terminal, not through the assistant.

**Server check.** For a required check on a hosting service, use a clean checkout with full
history, reviewed Python and Git, no project credentials, and a read-only trusted verifier
and signers file configured outside the repository. Take `BASE_SHA` from the trusted target
branch, never from the candidate:

```
python3 -I /trusted/loop.py gate "$BASE_SHA"
```

Require success through branch protection configured outside the repository. Do not run
candidate workflows with privileged access. The base must already contain
`.founderloop/events.jsonl`. The verifier checks the prior history prefix and the signature
over the latest entry. It cannot stop a local administrator rewriting unsigned history or
replacing the local verifier; a fresh clone has no local anchor. Lasting trust needs the
protected base and the external signer.

## Monitor scope and limits

- Polls about every three seconds plus scan time and hashes file contents, which can be slow
  on large projects. Stores file names, hashes and summaries, not file contents.
- Misses edits reverted between scans, empty folders and permission-only changes.
- Ignores Git-ignored untracked files, `.env*`, common key files, `__pycache__`, generated
  reports and the signature. Tracked files can still have sensitive names.
- Symlinks and nested repositories are not supported. Keep line endings (LF), Python version
  and paths consistent across machines; use forward slashes on Windows.
- The dashboard does not authenticate itself. A clean external gate is the release signal.
- If verification fails, keep a copy, compare with the last protected baseline and investigate
  before restoring. Never delete `.git/founder-loop/anchor` to silence an error.

## Local code graph and optional SpannerCG

`recall`, `impact` and the dashboard's "What could change" use a local graph of Python and
relative JavaScript/TypeScript imports (including `index` files and `@/` paths under `src`).
Impact walks reverse dependencies, declared `depends` links and likely test names. Dynamic
routing, other aliases, generated code and other languages need manual review. Function
references are file and line hints, not execution traces.

Optional, for users with an approved, indexed SpannerCG backend
(https://codelabs.developers.google.com/spannercg-code-graphs-ai-agents): review indexing
scope, source retention and charges first. FounderLoop never provisions a database, installs
the CLI or publishes source. Set `FOUNDER_SPANNERCG` to the exact approved repo name, then run:

```
python3 -I .product-framework/loop.py spanner demo/app impact book
python3 -I .product-framework/loop.py spanner demo/app callers book
python3 -I .product-framework/loop.py spanner demo/app affected src/booking.ts
```

These read-only queries go through the installed `spannercg` CLI. Compare with the local graph
and record differences in a handoff. External results never certify a feature. Unset the
variable to disable. `graph_test.py` runs a simulated CLI check.

## Notebook page, code map and GitHub check

- `MY-NOTEBOOK.html` edits the notebook files in place through the browser's File System
  Access API (Chrome and Edge on desktop). It makes no network requests.
- The page keeps a snapshot of every project file's size and modification time in the
  browser's IndexedDB, outside the project folder, and compares it with the paths named in
  backticks in the handoff. Skipped folders include `.git`, `node_modules`, build output and
  virtual environments; the scan stops at 5,000 files.
- It also keeps a copy of each text file up to 300 KB (30 MB in total) in IndexedDB to show
  exact line changes. Files that usually hold secrets (`.env*`, keys, credentials) are never
  copied or shown, and values that look like secrets are hidden in the blind-review message.
- Approvals use ECDSA P-256 with SHA-256. The private key is a non-extractable WebCrypto key in
  IndexedDB. `APPROVAL-KEY.json` holds the public key, and `APPROVALS.jsonl` holds one signed
  line per decision: proposal ID, decision, time, and a hash of the first five columns.
  The newest valid line for an ID wins, so an undone approval cannot be replayed.
- The GitHub check applies the same comparison to a pull request's real diff.
- `03-PROJECT-MEMORY/CODE-MAP.md` is generated on every sync from the import graph and
  `requirements.json`: each feature's code, tests and dependencies, and each file's users.
- Changes to `REQUESTS.md`, `FEEDBACK.md` and `PROPOSALS.md` do not expire test results, so a
  founder's approval does not force a retest. Any other notebook change still does.
- `install.py --github` adds `.github/workflows/founderloop.yml` and
  `.github/founderloop/plan_check.py`. On a pull request the check fails when code changed
  without a handoff note, when the note's file list is missing, incomplete or untrue, or when
  the FounderLoop rules were removed. It warns about wrong line numbers, removed founder notes
  and untried examples.
- Once `APPROVAL-KEY.json` is on the main branch, the check also fails on a proposal marked
  approved or done without a valid signature, on a replaced or removed key, and on edits to
  `MY-NOTEBOOK.html` or the check itself. Before that, it only warns about new approvals.
- The workflow uses `pull_request_target`, so the workflow, the script and the key all come from
  the main branch. It fetches the pull request only as Git data and never runs code from it. Do
  not add steps that check out, build or test the pull request to this workflow.

## Upgrading

**Lite to Pro:** run `python3 install.py --pro /path/to/project` on a clean working tree. Your
notes stay. `HANDOFF-LOG.md` remains as earlier history; turn `EXAMPLES.md` into
`requirements.json` entries in the first Pro session.

**From 1.0 to 2.0:** 2.0 replaces the twenty numbered folders with five. On a backup branch,
with the monitor stopped (`loop.py off`):

| 1.0 location | 2.0 location |
| --- | --- |
| `16-AUDIT-HISTORY/events.jsonl` | `.founderloop/events.jsonl` (move intact; the chain is path-independent) |
| `12-ORIGINAL-INTENT/requirements.json` | `04-CHECKS/requirements.json` |
| `14-VERIFICATION/review.sig` | `.founderloop/review.sig` |
| `02-MY-IDEAS/*` | `01-MY-IDEA/IDEA.md` and `REQUESTS.md` |
| `03-PRODUCT`, `04-DESIGN`, `05-TECHNOLOGY` | `02-PLAN/` |
| `07-PROJECT-MEMORY/DECISIONS.md`, `PROJECT-CONTEXT.md` | `03-PROJECT-MEMORY/DECISIONS.md` |
| `08-SECURITY-AND-COMPLIANCE`, `10-DEPLOYMENT` | `05-SAFETY-AND-LAUNCH/` |
| `06`, `09`, `11`, `13`, `15`, `17`–`20` | Generated or retired; archive outside the project |
| `PRODUCT-FRAMEWORK.md`, `START-HERE.txt` | This file and `README.md` |

Then replace `.product-framework/` and the agent instruction files, run `sync`, rerun every
test, save a new handoff, review `git diff` and get a new signature. Old signatures do not
carry over. No automatic migration runs. For 0.x histories, import a copy as
`.founderloop/legacy.jsonl`; old history is reference material, not signed evidence.

## Self-tests

In the blank kit: `python .product-framework/selftest.py`, `meaning_test.py` and
`graph_test.py` from the `Pro` folder, and `python kit_test.py` from the kit root. They only
write to temporary folders.
