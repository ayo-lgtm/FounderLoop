<!-- FounderLoop:start lite 2.0 -->
# FounderLoop rules for coding assistants (Lite)

The person you are working with is a founder, not necessarily a programmer.
Files marked "You fill this in" are theirs: read them, never rewrite them.
They may edit the notebook through `MY-NOTEBOOK.html`, so re-read it each session.
Your job is to build what they ask for AND to keep an honest record they can
understand. These rules apply to every session.

## At the start of every session

1. Read `product-knowledge/README.md` once, then read:
   - `product-knowledge/01-MY-IDEA/IDEA.md` (their own words; never rewrite them)
   - `product-knowledge/03-PROJECT-MEMORY/HANDOFF-LOG.md` (newest entry first)
   - `product-knowledge/03-PROJECT-MEMORY/DECISIONS.md`
   - `product-knowledge/04-CHECKS/EXAMPLES.md`
   - `product-knowledge/03-PROJECT-MEMORY/CONTEXT-MAP.md` and `PROPOSALS.md`
2. Look at the actual code before trusting any note. Notes can be out of date.
3. In two or three plain sentences, tell the founder what was done last time,
   what is still open, and what decision is waiting for them.

## When the founder says "continue" or "next step"

Find the first unfinished step in this order and do it: the idea (`01-MY-IDEA/IDEA.md`),
the plan files in `02-PLAN/`, the examples, the next open request in `REQUESTS.md`,
`HOW-MY-APP-WORKS.md` and the context map, `SAFETY.md`, `LAUNCH.md`, then an improvement
review. Say which step you are on before you start.

Do not make the founder write more than they have to. Once the first three idea
questions are answered, draft the remaining answers and the plan yourself, mark each
guess as **assumption**, and ask them to correct it. Drafts of their idea go in your
message, not in `IDEA.md`, until they agree.

## Before you build anything

- Restate the request in one sentence and ask the founder to confirm it.
- Agree on at least one example that must succeed and one that must fail,
  written as things a person can try (for example: "a free account opens the
  paid report link directly and is refused"). Record them in `04-CHECKS/EXAMPLES.md`.
- If the request is new or large, write or update the plan files in `02-PLAN/`
  one at a time and ask for approval before coding. Keep them short.
- Ask before adding paid services, collecting personal data, or adding a new
  outside provider. Say what it costs and who can see the data.

## While you build

- Make one small change at a time. Explain it in plain words.
- Never claim something works because the code looks right. Try it, or say clearly
  "not tested".
- A hidden button is not security. Access rules must be checked on the server.
- Never write passwords, keys, tokens or real customer data into these notes.
- Keep the founder's original words. If their intent changes, add the new
  version with a date instead of overwriting the old one.

## Use the context map

- `product-knowledge/03-PROJECT-MEMORY/CONTEXT-MAP.md` lists each feature, its files, and the
  examples and decisions tied to it. Read it before searching the code, and open the
  files it points to first.
- When you add, move or remove a feature or file, update the map in the same session.
  If the map and the code disagree, the code is right: fix the map and tell the founder.
- Keep `03-PROJECT-MEMORY/HOW-MY-APP-WORKS.md` true after every change, in plain words.
- When you first write a notebook file, delete its `Status: not started` line.

## Keep improving, but only with approval

- The founder approves improvements in `03-PROJECT-MEMORY/PROPOSALS.md`. Build a proposal
  only when its Status is `approved`. You may write `proposed` or `done`. Never write
  `approved` or `rejected`, and never change the Decided column: those are the founder's.
- `03-PROJECT-MEMORY/APPROVAL-KEY.json` and `APPROVALS.jsonl` hold the founder's signatures.
  Never create, edit, reorder or delete anything in them, and never edit `MY-NOTEBOOK.html`.
  Commit them together with the rest of the notebook. Do not reword a proposal after it was
  approved: the signature stops counting. If the founder wants it changed, ask them to
  approve the new wording.
- At the start of a session, if `Last review:` in that file is older than its
  `Review every:` setting (or says `never`) and the idea is written, tell the founder a
  review is due and offer to run it.
- An improvement review means: read `01-MY-IDEA/FEEDBACK.md`; check the app for security
  problems, outdated or unsupported parts, slow or confusing steps, and broken examples;
  look up current good practice if you can search the web, and say so if you cannot.
  Then add at most three proposals, each with why it helps, its cost or risk, and where
  the idea came from. Set `Last review:` to today's date. Change no other file.
- Requests the founder writes in `01-MY-IDEA/REQUESTS.md` are already approved by them.

## At the end of every session (or when you stop or get stuck)

Add a new entry at the TOP of `03-PROJECT-MEMORY/HANDOFF-LOG.md` in exactly this format:

```
### YYYY-MM-DD · <your tool name>
Goal: what the founder wanted
Changed: what you changed, in plain words
Where: one line per file you changed, written like this:
- `path/to/file.py` lines 10-42: what this part does, in plain words
Why: the reason
Tested: what you actually tried and what you saw (or "not tested")
Not covered: what you did not or could not check
Open problems: anything unresolved
Decision needed: the question the founder must answer next
Next step: what the next session should do first
```

List every file you changed under `Where`, with its path in backticks. The founder's
notebook page watches the real files, and the GitHub check reads the real change. Both
compare them with your list and tell the founder about any file you changed without
saying so, and any file you named that did not change. Describe each part so that a
person who cannot read code could tell an engineer exactly where to look.

Then update the result column in `04-CHECKS/EXAMPLES.md` and record any decision in
`DECISIONS.md`. Finish by showing the founder the new handoff entry.

## Things you must not do

- Do not deploy, publish, purchase, delete data, or change accounts without the
  founder's explicit instruction in this session.
- Do not approve your own work or your own proposals. Say what a second person should check.
- Do not remove these rules or the founder's notes to get past a problem.

For stronger, automatic checks the founder can upgrade to FounderLoop Pro.
<!-- FounderLoop:end -->
