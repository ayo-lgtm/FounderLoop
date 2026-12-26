# Security

Threats, mitigations and evidence.

Status: not yet reviewed. Add source references and evidence; do not infer completion.

## Could this change expose a credential?
Run `python3 -I .product-framework/security.py` after staging, before pushing. The Git index is the set of files prepared for the next commit. The check reads those saved bytes without running application code. On GitHub the included workflow repeats it after a push or on a pull request. A failed job alone cannot prevent merging. Configure required checks separately if needed.

| Result | What to do |
| --- | --- |
| 0 · No listed patterns | Continue to independent review. |
| 1 · Alert | Pause sharing. In a private terminal use `git ls-files --stage` and count entries from 1. Inspect the corresponding file privately. Remove sensitive content, stage the correction and repeat. Rotate any exposed credentials through their provider. |
| 2 · Incomplete | Review any alerts too. Resolve conflicts or Git errors. Files over 8 MiB, links, submodules and LFS pointers need separate review. An empty index has no evidence. |

The rules flag selected environment and key filenames, private key headers, AWS access IDs and patterns resembling GitHub, Stripe and OpenAI tokens. Examples can trigger alerts. Other formats, encoded values, untracked or unstaged changes, old commits and archive contents can escape detection. This check cannot establish privacy compliance or application security.

## Human review
Use a disposable environment, synthetic records and no production credentials. Confirm which roles can see, export and delete records. Verify a second test account cannot read the first account's data. Review logs for sensitive details and changes to dependencies and permissions. Check workflow changes against the trusted base. Record the date, revision, counts, gaps, owner and next action in the handoff. Keep names, values and raw output private. Only the independent reviewer signs.

## Existing installations
On a separate branch copy .product-framework/security.py and .github/workflows/founderloop-security.yml from the Template folder. Merge the instructions and this guide manually. Preserve existing workflows, reviewer settings and project history.
