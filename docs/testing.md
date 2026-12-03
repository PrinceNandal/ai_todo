# Testing

Run `pytest` from the repository root. On `main` after S7 was merged (commit `7f3f533`), all 122 tests passed. The AI is always mocked in tests (`tests/conftest.py` removes the key), so tests never call Gemini.

## Manual acceptance checks (S1-S14)

| Story | Result | Evidence |
|---|---|---|
| S1 | Pass | Started the app and opened the home page. |
| S2 | Pass | Added entries and confirmed they remained after restarting the server. |
| S3 | Pass | Added an entry from the standard form. |
| S4 | Pass | Confirmed saved entries appeared on `/` after restart. |
| S5 | Pass | Marked an entry done, then used Undo; done entries moved below open entries. |
| S6 | Pass | Mocked tests pass; the real Gemini smoke test (two calls) is recorded in PR #13. |
| S7 | Pass | Real Gemini check (gemini-2.5-flash, 2026-12-03) through `/quick-add/`: "I have to go shopping tomorrow at 4 p.m." became "go shopping", due 2026-12-04 16:00. Two earlier tries hit a Gemini ServerError and correctly saved the raw text with the "AI was not used" notice. |
| S8 | Pass | Deleted an entry and accepted the confirmation dialog. |
| S9 | Pass | Added an entry with a due date and time; both appeared in the list. |
| S10 | Pass | Edited an entry and confirmed the updated title and saved details. |
| S11 | Pass (tests) | Filter open / done / all and unknown value covered by tests; click through in the browser still to do. |
| S12 | Pass (tests) | Priority select, default Medium, invalid value covered by tests; checked with HTTP requests by Anush. |
| S13 | Pass | Tests cover user choice wins and fallback to Medium; real Gemini call answered `low` (8.9 s), one call failed and fell back (PR #33). |
| S14 | Pass | Tests cover button only for long notes, saved summary, failure message; real Gemini call returned a correct one-sentence summary after one ServerError (PR #34). |
| S18 | Pass | Mocked tests cover AI tags used, typed tags kept, failure saves without tags; one real `suggest_tags` call (gemini-2.5-flash, 2026-12-03) for "Buy books for the statistics exam" returned `study`, `shopping`, `exam` in 1.1 s. Click through in the browser still to do. |
| S21 | Pass (tests) | Mocked tests cover both suggestions used, either one failing, no key, and a failed parse; click through in the browser still to do. |
| S22 | Pass (tests) | Mocked tests cover the mark after AI choices, none for user choices or failures, and removal after saving the edit page; one real quick add (gemini-2.5-flash, 2026-12-03, temporary database, 12.7 s) got a date and AI priority `high` with one mark, while the tag call hit a ServerError and was left unmarked. Click through in the browser still to do. |
| S24 | Pass (tests) | Tests cover only done entries deleted, the message count, GET returning 405, and the button hidden without done entries; click through in the browser (including the confirm dialog) still to do. |

## Known bugs and limitations

- Gemini (free tier) often answers with a ServerError. The app then falls back (raw text, Medium priority, "summary not available"), but the AI features feel unreliable.
- An AI call can take up to 10 s (deadline in `ai.py`). Adding an entry with default priority and no tags makes two calls (up to 20 s); quick add makes three (up to 30 s).
- AI priority and tags are not suggested on the edit page. When quick add cannot read the text, it saves it as-is and asks for no suggestions.
- Picking Medium on purpose looks the same as keeping the default, so the AI may change it (S13).
- Quick add does not fill the note.
- Title, note and quick-add text are sent to Google when a key is configured.
