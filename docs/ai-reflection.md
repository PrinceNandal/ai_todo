# AI reflection

## Vismay

- **Accepted:** For S5 (#6), I accepted the AI-drafted POST-only done/undo route, controls, and focused tests after the tests passed (24 passed at that point).
- **Changed:** I changed the delivery plan from pushing directly to `main` to using a feature branch, following the repository's protected-main rule.
- **Rejected:** Once I found that S5 had already landed on `main` through another PR, I did not try to merge a duplicate implementation.

## Prince

Pending Prince's own example of AI output he accepted, changed, or rejected.

## Anush

**How I used AI:** I used Claude Code for my stories. It wrote the code and tests, ran them, and prepared the commits and pull requests.

| Story | PR | What the AI produced | What happened to it |
|---|---|---|---|
| S3 Add an entry | #12 | Add form, empty-title error, redirect after saving, tests | Reviewed by Prince and merged |
| S6 AI client | #13 | `entries/ai.py` with a 10 s limit and fallback, mocked tests | Merged after a review comment from Prince |
| S9 Due date and time | #20 | Date and time pickers, tests | Approved by Prince and merged |
| S12 Priority | #29 | Priority menu, tests | Approved by Prince, who resolved a merge conflict with the edit story |
| S13 AI suggested priority | #33 | Priority suggestion, tests that cannot use a real key | Approved by Prince, who resolved a merge conflict with the summary story |

**What testing showed:** mocked tests passed, but real Gemini calls were less reliable. With `gemini-2.5-flash`, a quick-add call took 1.0 s, a priority call took 8.9 s, and another failed with a server error after 9.9 s. The app's fallback covers such failures. A known limit of S13 is that choosing Medium on purpose looks the same as keeping the default, so the AI may change it.

**Accepted:** I accepted the code for my stories as the AI wrote it.

**Changed or rejected:** I did not change or reject any of that code.

**How I checked the AI's work:** I read the diffs and relied on review on GitHub.

**What I would do differently:** I would read the diffs before opening a pull request, click through each feature in the browser before asking for review, and keep API keys only in `.env`, never pasting them into a chat.

## Shared conclusion

Pending team discussion.
