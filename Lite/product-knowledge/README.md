# Your project notebook

This folder is where you and your AI coding assistant keep track of what you are
building, what was actually done, and what still needs your decision. You only
need to write in folder 01. Your assistant fills in the rest and explains it to you.

| Folder | What it's for | Who writes it |
| --- | --- | --- |
| `01-MY-IDEA` | What you want, in your own words | You |
| `02-PLAN` | The product plan: features, screens, technology, data | Your assistant, after you approve |
| `03-PROJECT-MEMORY` | What happened each session and what you decided | Your assistant |
| `04-CHECKS` | Examples that must work and must fail, and what happened when tried | Together |
| `05-SAFETY-AND-LAUNCH` | Who can see data, what it costs, how to go live and undo | Your assistant, you approve |

## How a session works

1. **Start:** tell your assistant "Read AGENTS.md and tell me where we are."
2. **Agree:** before building, agree on one example that must work and one that must be refused.
3. **Build:** one small change at a time.
4. **Check:** ask to see the example tried both ways. "It should work" is not a result.
5. **Close:** ask for the handoff entry. Read "Decision needed" and "Open problems".

## Words you'll see

- **Handoff:** a short note at the end of a session so the next session (or a different AI) can continue.
- **Example / check:** a concrete situation you can try, with the result you expect. Include one that must fail.
- **Tested vs not tested:** tested means someone actually tried it and saw the result. Code that "looks right" is not tested.
- **Server:** the part of your app that runs on a computer you control, not in the visitor's browser. Access rules belong there.
- **Database:** where your app stores information so it is still there tomorrow.
- **Deploy:** putting a version of your app on the internet for real users.
- **Environment variable / secret:** a password or key your app needs. It never goes into these notes.

## Keep it private

This notebook describes your product and may mention how it works inside. Do not
publish it. To share FounderLoop with someone, share the original blank kit.

**Pro version:** if `MY-PRODUCT.html` exists in your project root, you have FounderLoop Pro.
Open it in a browser after each session. Pro adds automatic change tracking, tests
that compare your examples with what the code really does, and an optional signed
review. See `ADVANCED.md` in this folder for the technical details.
