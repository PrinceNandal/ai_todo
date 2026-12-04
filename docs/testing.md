# Testing

Run `pytest` from the repository root. On `main` after S24 was merged (commit `2ef7d7d`), all 217 tests passed. The AI is always mocked in tests (`tests/conftest.py` removes the key), so tests never call Gemini.

## Coverage

CI runs `pytest -q --cov=src/entries --cov-report=term-missing` (D13, #133), so every run prints which lines no test reaches. Run the same command locally after `pip install -r requirements.txt`.

On 2026-12-04 (326 tests): **98 %** overall; `ai.py` 100 % (was 86 %: `plan_day` had no tests, now `tests/test_plan_day_ai.py`), `views.py` 97 %, `models.py` 97 %. The lines still missed are defensive day-plan checks against a changed session.

## Acceptance checks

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
| S11 | Pass | Browser check (2026-12-03): Open hid the done entry, Done showed it, and All showed the entry. |
| S12 | Pass | Browser check (2026-12-03): added an entry with High selected and confirmed High priority appeared in the list. |
| S13 | Pass | Tests cover user choice wins and fallback to Medium; real Gemini call answered `low` (8.9 s), one call failed and fell back (PR #33). |
| S14 | Pass | Tests cover button only for long notes, saved summary, failure message; real Gemini call returned a correct one-sentence summary after one ServerError (PR #34). |
| S15 | Pass (tests) | 8 tests: title or note matches, case ignored, works with the open/done filter, empty search shows all, "no matches" message. Click through in the browser still to do. |
| S16 | Pass (tests) | Tests cover due-date order with undated entries last, newest order, sort kept together with filter, search and tag, current link highlighted. Click through in the browser still to do. |
| S17 | Pass (tests) | 11 tests in `tests/test_tags.py`: comma-separated tags saved lower-case without duplicates, too-long tag rejected, tags shown and clickable as a filter, edit page keeps them. Click through in the browser still to do. |
| S18 | Pass | Live check with a real key (gemini-2.5-flash, 2026-12-03, temporary database, Prince): the add form with no tags and default priority for "Buy books for the statistics exam" saved tags `shopping`, `study` and priority High in 2.0 s, both with an "AI suggested" badge in the list (headless Chrome screenshot). Vismay's browser check without a key: the entry was saved without tags or marks, as the fallback should. |
| S19 | Pass | Tests: a ServerError then success returns the answer, two ServerErrors return `None`, client errors and bad answers are not retried, the retry stays within the 10 s deadline. Three real calls (gemini-2.5-flash, 2026-12-03) all worked. |
| S20 | Pass (tests) | Parametrized rules test (past date, today with past/future time, no date, done entries) in Berlin time, and a list test that only overdue entries get the mark. Click through in the browser still to do. |
| S21 | Pass | Live check with a real key (gemini-2.5-flash, 2026-12-03, temporary database, Prince): quick add "Urgent: submit the tax form tomorrow at 9 a.m." gave due 2026-12-04 09:00, priority High and tags `admin`, `finance`, `taxes` in 11.7 s. Vismay's browser check without a key: the raw text was saved with "AI was not used; the text was saved as-is." |
| S22 | Pass | Live check (same run as S18/S21): both entries showed "AI suggested" next to the AI priority and the AI tags (4 badges). Vismay's browser check without a key: a user-chosen High priority and the no-key fallback showed no AI mark. |
| S23 | Pass (tests) | Tests: links show global Open/Done/All counts, counts ignore search and tag, zero counts on an empty list. Click through in the browser still to do. |
| S24 | Pass | Browser check (2026-12-03): canceled the confirm and the done entry remained; confirmed deletion and saw "Deleted 1 done entries." while the open entry remained. Clear done button was hidden once no done entries remained. |
| S25 | Pass | All 204 tests still pass. Screenshots in headless Chrome (2026-12-03, sample data in a temporary database) at 1100 px and 390 px width: cards, buttons, tab filters and badges as intended, no horizontal scrolling on the phone width; on the edit page date, time and priority share one row on wide screens. |
| S26 | Pass | 6 new tests in `tests/test_ux.py` (busy text on both add forms and Summarize, search count singular/plural, Clear search keeps the sort, AI badge text); 210 tests pass. Screenshots at 390 px: done entries readable, buttons 44 px, search line and AI badges in place, example text fits. Browser check (2026-12-03, isolated database): clicking Quick add showed "Adding…", disabled the button, and a second click did not fire. |
| S29 | Pass (tests) | Tests cover add (order kept, empty or too long title shows an error), toggle, delete, progress such as 2/4, steps unchanged when the entry is marked done or edited, and cascade delete. Click through in the browser still to do. |
| S30 | Pass (tests) | Mocked tests cover a good answer saved in order, cleaning, cut to six steps, bad answers, a failed call and no key (nothing saved, message shown), and no AI call for done entries or existing steps. One real call (gemini-2.5-flash, 2026-12-04, temporary database, 8.6 s) for "Prepare for the statistics exam" saved four steps. Click through in the browser still to do. |
| S34 | Pass (tests) | Tests cover the message with and without date and time, escaping of the title, the typed text kept in the note, a past AI date not saved, and unchanged behaviour without AI. Click through in the browser still to do. |
| S37 | Pass (tests) | Tests cover umlaut search in any case, tag-name matches, counts following search and tag, the empty message naming the filter, and Clear done staying visible. Click through in the browser still to do. |
| S44 | Pass (tests) | Tests cover marking done and undo, the Monday week boundary in local time, old done entries not counted, and the admin. Click through in the browser still to do. |
| S49 | Pass (tests) | Mocked tests cover todos found and added, none found, a failed call and bad answers (nothing saved), a short note (no AI call), a changed note, and a second click. One live call (2026-12-04, sample note of 328 characters, 5.1 s) returned the three real todos and skipped the small talk. Click through in the browser still to do. |
| S50 | Pass (tests) | 9 tests in `tests/test_snooze.py`: Tomorrow and Next week (next Monday) keep the time, an entry without a date, the week boundary in Berlin time (Sunday 23:30 UTC is Monday), Saturday, done entries (no buttons, POST ignored), unknown choice, GET refused, CSRF. Click through in the browser still to do. |
| S51 | Pass (tests) | Mocked tests cover the three lists, the Monday boundaries of this and next week in local time, a good answer shown and not saved, bad answers, a failed call and no key (lists still shown, message), and no AI call on GET. One live call (2026-12-04, four sample entries, 2.1 s) returned three sentences; screenshot of the page in headless Edge. Click through in the browser still to do. |
| S52 | Pass (tests) | 30 tests in `tests/test_backup.py`: dated file name and full content, round trip into an empty database gives the same data (created dates included), tags reused by name, defaults for a minimal entry, bad JSON, bad encoding, deep nesting, wrong app or version, 14 kinds of bad entry (one bad entry saves none), too large, no file, POST and CSRF, imported HTML escaped. Click through in the browser still to do. |
| S39 (#93) | Pass | Tests cover priority chips, form labels, placeholder, delete confirmation, and Clear done. Browser checks at desktop and 375 px in light and dark modes: only overdue entries have the red border; `! High` appears, Medium has no chip, Clear done is a text button, the confirmation names the entry, and the placeholder fits. |
| S40 (#105) | Pass | CSS follows the system color scheme with no theme toggle or theme JavaScript. Browser checks at desktop and 375 px found no horizontal overflow; measured text contrast was at least 4.67:1 in light mode and 4.83:1 in dark mode across the UI color pairs. |
| S41 (#106) | Pass | Browser checks: `n` and `/` focus quick add and search from outside fields; typing in a field and Shift+N are not intercepted; Escape blurs it. The shortcut hint is covered by `tests/test_ux.py`. |
| S42 (#107) | Pass | Tests cover all three examples, global entry state, and search/tag/open/done filters. Browser check: selecting an example fills quick add without creating an entry. |
| S53 | Pass (tests) | Tests cover what is copied (title with " (copy)", note, priority, tags, unticked steps in order) and what is not (due date and time, done, summary, AI marks), a long title, the message, GET and a missing CSRF token refused. Click through in the browser still to do. |
| S54 | Pass (tests) | Mocked tests cover a good answer shown and not saved, typed but unsaved values kept, too long, empty and unusable answers, a failed call, an empty title (no call) and GET refused. One live call (2026-12-04, 2.2 s) turned "go to the thing w/ anna re budget" into "Meet with Anna regarding the budget"; "Use it" and "Keep mine" checked in headless Edge. Click through in the browser still to do. |

## Known bugs and limitations

- The progress line counts entries that still exist: deleting a done entry (or Clear done) lowers it (S44).
- Gemini (free tier) often answers with a ServerError. The app then falls back (raw text, Medium priority, "summary not available"), but the AI features feel unreliable.
- An AI call can take up to 10 s (deadline in `ai.py`). Adding an entry with "Let AI choose" or no tags makes one call (up to 10 s), since S35 (#89); quick add makes one (up to 10 s), since D9 (#94).
- AI priority and tags are not suggested on the edit page. When quick add cannot read the text, it saves it as-is and asks for no suggestions.
- Quick add does not fill the note.
- Title, note and quick-add text are sent to Google when a key is configured.
- Live browser checks for S18, S21 and S22 still need a configured Gemini key; only their no-key fallback was checked in this environment.
