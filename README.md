# FounderLoop
**A project notebook for people building software with AI.** Created by Ayomikun Samson Olabisi · MIT

[Download the starter](https://github.com/ayo-lgtm/FounderLoop/archive/refs/heads/main.zip) and unzip it. Open **START-HERE.html** in a browser. Choose the studio example first. Then give the setup prompt to a coding assistant that can edit your files.

## What can I trust?
Compare the requested outcome, the builder's prediction and the measured result. A local example says nothing about live customers. Folder 07 keeps the handoff. Folder 12 holds approved examples. Folder 20 estimates which other features could change. A reviewer signs only after checking the implementation.

## Existing project
Keep this kit outside the application. From the kit run `python3 install.py "/path/to/clean-project"`. Add `--dry-run` to preview. Windows users can use `py -3`. Installation adds files without committing, refuses conflicts and creates a first snapshot. Use Git and Python 3.10+. See [technical guide](Template/PRODUCT-FRAMEWORK.md) for monitoring, review and safe upgrades.

## Before sharing
Publish only the untouched distribution. Project histories can include sensitive information. No cloud account is required. The optional graph integration needs separate setup. [Example evidence](Example/SESSION-HANDOFF.md) · [License](LICENSE)

## Try the kit
Open [the handbook](Handbook.html) locally after extracting the ZIP. The [first-use study](FOUNDER-TEST.md) is a facilitator guide. For a personal project, use the installer to copy only the blank framework. The GitHub template copies the entire distribution, including its fictional example. Keep your own application in a separate folder.

## Verification
Run `python make_example.py` in a clean kit to recreate the sample history. The optional graph job uses only synthetic files on an ephemeral Linux runner. It is restricted to this upstream repository. No one needs a cloud subscription to run the local starter. The optional interface test requires Playwright and Chromium.

## Before sharing a project
New installations include a local credential check and a GitHub Actions workflow for pushes and pull requests. Setup checks existing indexed files before copying. Empty projects get their first check after staging. Review the workflow before committing it. GitHub runner usage may count toward your account allowance. See [what the check covers and how to respond](Template/product-knowledge/08-SECURITY-AND-COMPLIANCE/SECURITY.md).
