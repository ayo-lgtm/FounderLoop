# FounderLoop

**A project notebook for people building software with AI.** It remembers what you asked
for, what actually got built, what was really tested, and what still needs your decision.
That works across sessions and across tools. Created by Ayomikun Samson Olabisi · MIT

## Start here

[Download the kit](https://github.com/ayo-lgtm/FounderLoop/archive/refs/heads/main.zip), unzip it,
and open **START-HERE.html** in your browser. Choose **I have an idea** or **I already have a product**. Copy the instructions into your AI builder. For an existing product, ask it to draft your notebook from evidence before changing anything. **Explore my files** previews local folder names and file types without uploading them.

### Optional advanced setup

| You build with… | Use | Needs |
| --- | --- | --- |
| Lovable, Bolt, Replit, v0, or a chat (ChatGPT, Claude) | **Notebook.html**: copy-paste, nothing to install | A browser |
| An assistant that edits files (Claude Code, Cursor, Copilot, Gemini CLI, Codex) | **Lite**: a five-folder notebook in your project, plus `MY-NOTEBOOK.html`, one page where you fill in your part and approve changes | Chrome or Edge to edit on the page (Python to use the installer) |
| The same, plus automatic checks | **Pro**: Lite plus a dashboard and tests that compare expected, claimed and measured results | Git, Python 3.10+ |

You can move from Notebook to Lite to Pro at any time without losing notes.
The [handbook](Handbook.html) has a ready-made prompt for every step, from describing your
idea to launching, each followed by a check you do yourself.

## What's in the kit

- `START-HERE.html`: the only page you need to open first.
- `Notebook.html`: notebook for browser builders. It stays in your browser, works offline and doesn't track you.
- `Handbook.html`: 15 prompts with checks.
- `Lite/`: the files Lite adds to a project. You can also copy them in by hand.
- `Pro/`: what Pro adds on top: the monitor, the checks and the dashboard.
- `GitHub/`: an optional check for projects on GitHub. It compares every pull request with your notebook and opens a weekly reminder to run an improvement review. Add it with `--github`.
- `Example/`: a fictional studio booking app with its recorded history.
- `install.py`: the installer. `python3 install.py PROJECT` for Lite, `--pro` for Pro, `--dry-run` to preview.

## Your notebook page

After installing, open `MY-NOTEBOOK.html` from your project folder in Chrome or Edge and choose
that folder. Other browsers show the notebook but cannot save changes to it. The page reads and writes the notebook files directly on your computer. Nothing is
uploaded, and there is no account.

- **My journey:** twelve steps from idea to a product that keeps improving. Each step says
  whether you or your AI writes it, and gives you the message to paste when it is the AI's turn.
- **Waiting for me:** the decision your AI is waiting for, and its improvement proposals with
  Approve and Reject buttons. Assistants are told to build only approved proposals.
- **What happened:** the notes your AI left after each session, and a check of whether they
  are true. The page watches your project's files itself. It lists files that changed
  without being mentioned, and files the report names that did not change. Each explained
  change links to that place on GitHub. A button builds a brief you can hand to an engineer.
- **Is the description right?** The page shows the exact lines that changed next to what your
  AI said about them, and warns when the report points to the wrong lines. It also prepares a
  message with only the real changes. A different AI describes them without seeing the first
  report, and you compare the two side by side.
- **Signed approvals:** when you press Approve, the page signs your decision with a key only
  your browser holds. An AI can type "approved", but it cannot sign. Unsigned approvals,
  proposals reworded after you approved them, and changes to your idea are shown with an
  undo button.
- **Map:** each feature, its files, and the examples and decisions tied to it. Assistants read
  this first so they open the right files. Pro also builds a code map automatically.

The same files can be edited by hand or on github.com. Each one starts with a line that says
who fills it in.

What the truth check can and cannot do: it proves which files changed and catches a report
that leaves some out, names ones that did not change or points to the wrong lines. No tool can
prove that a sentence describes code correctly. The blind second opinion is good evidence, not
proof. For money, logins and private data, also try your own examples or use Pro's tests.

### Turn approvals into a lock on GitHub

1. Install the check with `--github` and put it on your main branch.
2. Approve or reject one proposal in `MY-NOTEBOOK.html` and put that on GitHub too. The check
   shows a code. Merge only if the page shows the same code under "Your approval key".
3. On github.com open your repository, then Settings, Rules, Rulesets, New branch ruleset.
   Choose your default branch, tick "Require a pull request before merging" and "Require
   status checks to pass", and add `plan-check`. Private repositories need a paid GitHub plan
   for this step. Without it the check still shows red, but does not stop a merge.

From then on GitHub refuses approvals you did not sign. The lock is on GitHub: an AI can still
build unapproved work on your computer, and an AI that you let control your browser or your
GitHub settings could act as you. If you lose the key (cleared browser data, new computer),
make a new one on the page, approve again, and confirm the new code once on GitHub.

A file cannot wake an AI up. For improvements to happen regularly, something has to start a
session: you, a scheduled task in your AI tool, or the weekly GitHub reminder.

## What can I trust?

FounderLoop compares three things for every example: what you **expected**, what the AI
**claimed**, and what a test or a real try **observed**. A match covers only the examples
tried; it is not proof that the app is safe in every situation. A local result says nothing
about your live site. Pro can also record a signed approval from a reviewer, which is
still an approval, not a guarantee.

## Installing into an existing project

Keep the kit outside your app. Save your work in Git first (the installer refuses
pending changes so the install can be reviewed and undone). Existing `AGENTS.md`, `CLAUDE.md`
or `GEMINI.md` files are kept: FounderLoop adds its rules at the end between marker comments.
Nothing is committed for you. Windows users can run `py -3 install.py`.

Technical details for developers and reviewers, covering commands, the evidence protocol,
signed review, server checks, limits and upgrading from 1.0, are in
[Pro/product-knowledge/ADVANCED.md](Pro/product-knowledge/ADVANCED.md).

## Before sharing

Your project notebook describes how your product works. Keep it private. To share FounderLoop,
share this blank kit. No cloud account is needed for any edition.

## Checks

From the kit root: `python kit_test.py` (installer paths and documents), `python make_example.py`
(rebuilds the example history), and in `Pro/`: `python .product-framework/selftest.py`,
`meaning_test.py`, `graph_test.py`. `python ui_test.py` drives the pages in a browser and needs
Playwright with Chromium. The [first-use study](FOUNDER-TEST.md) is a guide for testing the kit
with real founders. That study hasn't been run yet.

[Example evidence](Example/SESSION-HANDOFF.md) · [License](LICENSE)
