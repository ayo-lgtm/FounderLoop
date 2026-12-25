# How Pro checks work

FounderLoop compares three things for every example:

1. **Expected** – what you, the founder, say should happen.
2. **Claimed** – what your assistant predicts the code will do.
3. **Observed** – what a test actually measured.

If any of the three disagree, the dashboard shows it in red. A match only covers the
examples listed, so ask for more examples when money or private data is involved.

## The requirements file (for your assistant)

`requirements.json` is a list. Each entry looks like this:

```json
[{"id":"REQ-1",
  "intent":"Only paying members can download reports",
  "acceptance":"A paid request succeeds and a free direct request is refused",
  "explanation":"The server checks membership before sending a report",
  "data":"Membership status from the user account",
  "cost":"Unknown until hosting is measured",
  "risk":"Shared download links may bypass the check",
  "manual":"Try the same link with a free and a paid test account",
  "sources":["access.py"],
  "tests":["probe.py"],
  "depends":[],
  "expected":{"paid download":true,"free download":false},
  "claims":{"paid download":true,"free download":false}}]
```

- Keep the founder's own words in `intent`. Use real file paths. State unknowns plainly.
- `expected` comes from the founder. `claims` is the builder's prediction, written before testing.
- `depends` lists other requirement IDs this one relies on.

## Test drivers

A test driver is a small script that calls your real application code with made-up
data and prints **one JSON object** whose keys match the example names. Run it with
`python3 -I .product-framework/loop.py test REQ-1`. Each driver has 90 seconds.

**Python** (`probe.py`):

```python
import json
from access import allowed
print(json.dumps({"paid download": allowed(True), "free download": allowed(False)}))
```

**JavaScript** (`probe.mjs`, needs Node.js):

```js
import { allowed } from './access.mjs';
console.log(JSON.stringify({ 'paid download': allowed(true), 'free download': allowed(false) }));
```

**TypeScript** (`probe.ts`, needs Node.js 22.6 or newer): Node runs TypeScript by removing
the types, so import files with their `.ts` extension and avoid `enum`. If your project uses
path aliases like `@/` or a build step, let the driver run your existing test tool and
summarise the result instead:

```js
// probe.mjs - runs one existing test file and reports pass/fail per case
import { execFileSync } from 'node:child_process';
const out = JSON.parse(execFileSync('npx', ['vitest', 'run', 'tests/access.test.ts', '--reporter=json'], { encoding: 'utf8' }));
const result = {};
for (const file of out.testResults) for (const t of file.assertionResults) result[t.title] = t.status === 'passed';
console.log(JSON.stringify(result));
```

Rules: print diagnostics to stderr, not stdout. Use different example names across all
drivers of one requirement. Never use real personal data or secrets: observations are
kept permanently in the project history. Review a driver before running it; it is
ordinary code with access to your computer.
