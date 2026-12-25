# FounderLoop

**A project notebook for people building software with AI.** It remembers what you asked
for, what actually got built, what was really tested, and what still needs your decision.
That works across sessions and across tools. Created by Ayomikun Samson Olabisi · MIT

## Start here

[Download the kit](https://github.com/ayo-lgtm/FounderLoop/archive/refs/heads/main.zip), unzip it,
and open **START-HERE.html** in your browser. It asks one question and gives you the right setup:

| You build with… | Use | Needs |
| --- | --- | --- |
| Lovable, Bolt, Replit, v0, or a chat (ChatGPT, Claude) | **Notebook.html**: copy-paste, nothing to install | A browser |
| An assistant that edits files (Claude Code, Cursor, Copilot, Gemini CLI, Codex) | **Lite**: a five-folder notebook in your project | Nothing extra (Python to use the installer) |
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
- `Example/`: a fictional studio booking app with its recorded history.
- `install.py`: the installer. `python3 install.py PROJECT` for Lite, `--pro` for Pro, `--dry-run` to preview.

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
