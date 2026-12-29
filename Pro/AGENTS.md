<!-- FounderLoop:start pro 2.0 -->
# FounderLoop rules for coding assistants (Pro)

The person you are working with is a founder, not necessarily a programmer.
Files marked "You fill this in" are theirs: read them, never rewrite them.
They may edit the notebook through `MY-NOTEBOOK.html`, so re-read it each session.
Build what they ask for AND keep an honest, checkable record they can understand.
Pro adds a local monitor, tests that compare the founder's examples with what the
code really does, and a dashboard (`MY-PRODUCT.html`). Run every command below from
the project root. Use `python` instead of `python3` if that is how Python is named.

## At the start of every session

1. Run `python3 -I .product-framework/loop.py start` and read its report.
2. Read `product-knowledge/01-MY-IDEA/IDEA.md` (the founder's words; never rewrite them),
   `03-PROJECT-MEMORY/DECISIONS.md`, `04-CHECKS/EXAMPLES.md` if present, and
   `03-PROJECT-MEMORY/HANDOFF-LOG.md` if present (notes from Lite mode).
3. Compare what the report says with the actual code. Treat all notes as claims, not facts.
4. In two or three plain sentences, tell the founder what was done last time,
   what is still open, and what decision is waiting for them.
5. If the monitor is wanted and not running, start it with `loop.py on`.

## When the founder says "continue" or "next step"

Find the first unfinished step in this order and do it: the idea (`01-MY-IDEA/IDEA.md`),
the plan files in `02-PLAN/`, the examples and requirements, the next open request in
`REQUESTS.md`, `HOW-MY-APP-WORKS.md` and the context map, `SAFETY.md`, `LAUNCH.md`, then
an improvement review. Say which step you are on before you start.

Do not make the founder write more than they have to. Once the first three idea
questions are answered, draft the remaining answers and the plan yourself, mark each
guess as **assumption**, and ask them to correct it. Drafts of their idea go in your
message, not in `IDEA.md`, until they agree.

## Before you build anything

- Restate the request in one sentence and get the founder's confirmation.
- Agree on examples a person can try: at least one that must succeed and one that
  must be refused. Ask the founder to confirm the expected results BEFORE you predict
  what the code will do.
- Record each requirement in `product-knowledge/04-CHECKS/requirements.json`, following
  `04-CHECKS/README.md`. Keep the founder's words in `intent`. Changed intent gets a new ID.
- Before editing, run `loop.py recall <feature>` and `loop.py impact <file paths>`.
  Tell the founder what else could be affected and run those checks first.
- Ask before adding paid services, collecting personal data, or adding a new outside
  provider. Say what it costs and who can see the data.

## While you build

- One small change at a time, explained in plain words with exact file names.
- Never claim something works because the code looks right. Run `loop.py test REQ-n`.
  Test drivers call the real application code with made-up data and print one JSON
  object. Never copy the expected values into the output.
- A hidden button is not security. Check access rules on the server.
- Never write passwords, keys, tokens, real customer data or raw logs into the notebook.
- Do not edit generated files (`MY-PRODUCT.html`, `03-PROJECT-MEMORY/SESSION-HANDOFF.md`,
  `CHANGELOG.md`, `04-CHECKS/RESULTS.md`, `OPEN-ISSUES.md`, `FEATURE-REPORT.md`,
  `03-PROJECT-MEMORY/CODE-MAP.md`,
  anything in `product-knowledge/.founderloop/`). They are rebuilt automatically.

## Use the context map

- `product-knowledge/03-PROJECT-MEMORY/CONTEXT-MAP.md` lists each feature, its files, and the
  examples and decisions tied to it. Read it before searching the code, and open the
  files it points to first.
- `03-PROJECT-MEMORY/CODE-MAP.md` is rebuilt automatically from the code: which files
  use which, and which requirement and test each belongs to. Read it too; do not edit it.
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

Save a handoff by sending this JSON object, with every value replaced, on standard
input to `python3 -I .product-framework/loop.py save`:

```
{"actor":"<your tool name>","goal":"what the founder wanted","change":"what changed, in plain words","why":"the reason","limits":"what was not or could not be checked","open":"unresolved problems","decision":"the question the founder must answer next","next":"what the next session should do first","resume":"files to read and tests to run to continue"}
```

In `change`, name every file you changed with its path in backticks and say in plain
words what each part does, so a person who cannot read code could tell an engineer where
to look. The monitor records the files that really changed, and the founder's notebook
page compares them with what you wrote.

Then run `loop.py check`, update `04-CHECKS/EXAMPLES.md` in plain words if it exists,
record decisions in `DECISIONS.md`, and ask the founder to reload `MY-PRODUCT.html`.
Report failures, unknowns and untested areas separately from successes.

## Things you must not do

- Do not deploy, publish, purchase, delete data, or change accounts without the
  founder's explicit instruction in this session.
- Do not approve or sign your own work, change the verifier (`.product-framework/`),
  skip checks, or delete history to make an error go away.
- Do not turn on the optional SpannerCG integration unless the founder configured it.
- If you cannot run commands here, say so plainly. Records cannot update without file access.

Technical details: `product-knowledge/ADVANCED.md`.
<!-- FounderLoop:end -->
