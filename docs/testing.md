# Testing

Run `pytest` from the repository root. At quick-add commit `f8eea45`, all 77 tests passed.

## Manual acceptance checks (S1-S10)

| Story | Result | Evidence |
|---|---|---|
| S1 | Pass | Started the app and opened the home page. |
| S2 | Pass | Added entries and confirmed they remained after restarting the server. |
| S3 | Pass | Added an entry from the standard form. |
| S4 | Pass | Confirmed saved entries appeared on `/` after restart. |
| S5 | Pass | Marked an entry done, then used Undo; done entries moved below open entries. |
| S6 | Pass | Mocked tests pass; the real Gemini smoke test (two calls) is recorded in PR #13. |
| S7 | Not done | Quick-add fallback was checked in the browser; live parsing needs a configured Gemini key. |
| S8 | Pass | Deleted an entry and accepted the confirmation dialog. |
| S9 | Pass | Added an entry with a due date and time; both appeared in the list. |
| S10 | Pass | Edited an entry and confirmed the updated title and saved details. |

## Known limitation

The S7 live Gemini path has not been manually verified in this environment because `GEMINI_API_KEY` is not configured. The no-AI fallback was verified and is covered by tests.
