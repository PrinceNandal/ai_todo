# Testing

Run `pytest` from the repository root. On `main` after S24 was merged (commit `2ef7d7d`), all 217 tests passed. The AI is always mocked in tests (`tests/conftest.py` removes the key), so tests never call Gemini.

## Latest run (2026-12-18, S65-S69)

On `main` (commit after #191): **573 passed**, coverage **98 %** (views 98 %, models 96 %). No pending migrations. A fresh clone with the README steps starts, migrates and passes all tests. The running app was probed with odd input (bad dates, months, ids, 100,000-character text, script tags in titles and tags, `next=` redirects to other sites, GET on POST-only URLs): no server errors, nothing unescaped, no open redirects. Bugs found and fixed: old French steps (#180), two date-dependent tests (#181), the 31 February quick add (#184), the vague voice error (#190). Voice itself needs a real microphone and browser, so it was not run here.

## Browser check after v1.0.0 (D11)

On 2026-12-04, `main` at 468 tests, a Playwright script drove the real Chrome through every story merged after v1.0.0 (27 checks), against an isolated database with sample data: all passed without a key; with a key all passed except one weekly review refused by Gemini's rate limit, which showed the correct fallback and worked on the next call. Screenshots at 1100 px, 390 px and in dark mode showed no sideways scrolling.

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
| S29 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): added a step on the edit page and ticked one; the card showed "Steps done: 1/3". |
| S30 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Suggest steps" said "Steps not available right now." without a key; with a key it saved 3-4 steps (1.6-1.9 s). |
| S34 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): quick add "Dentist tomorrow 4pm" said 'Added "Dentist", due Sat 5 Dec 16:00 (AI). Edit' (0.7-0.8 s); without a key "AI was not used; the text was saved as-is." |
| S37 | Pass (tests) | Tests cover umlaut search in any case, tag-name matches, counts following search and tag, the empty message naming the filter, and Clear done staying visible. Click through in the browser still to do. |
| S43 | Pass (tests) | Tests cover marking done and deleting several entries, singular and plural messages, nothing selected, unknown and junk ids, GET and missing CSRF token refused, and a named checkbox on each card. Also covered: returning to the filtered view, an outside `next` refused, repeating entries continuing once, and pinned entries. The confirm dialog was checked in headless Edge; a click-through by a person is still to do. |
| S44 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): the line showed "Done today: 1 · This week: 1" for the entry done today. |
| S49 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Find todos" on a 400-character meeting note found the three real todos and skipped the small talk (0.9-1.4 s); "Add them" said "Added 3 todos."; without a key "Not available right now."; the edit page fits 390 px. |
| S50 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Tomorrow" said 'Moved "Pay rent" to Sat 5 Dec.' |
| S51 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): with a key "Write my review" gave three sentences (3.8 s); without a key, and once with a key after about 10 calls in a minute (Gemini ClientError, probably the free-tier rate limit), the lists stayed and "Review not available right now." showed. |
| S52 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): downloaded notes-todos-2026-12-04.json and imported it again: the list doubled (14 to 28 entries) with "Imported 14 entries." |
| S39 (#93) | Pass | Tests cover priority chips, form labels, placeholder, delete confirmation, and Clear done. Browser checks at desktop and 375 px in light and dark modes: only overdue entries have the red border; `! High` appears, Medium has no chip, Clear done is a text button, the confirmation names the entry, and the placeholder fits. |
| S40 (#105) | Pass | CSS follows the system color scheme with no theme toggle or theme JavaScript. Browser checks at desktop and 375 px found no horizontal overflow; measured text contrast was at least 4.67:1 in light mode and 4.83:1 in dark mode across the UI color pairs. |
| S41 (#106) | Pass | Browser checks: `n` and `/` focus quick add and search from outside fields; typing in a field and Shift+N are not intercepted; Escape blurs it. The shortcut hint is covered by `tests/test_ux.py`. |
| S42 (#107) | Pass | Tests cover all three examples, global entry state, and search/tag/open/done filters. Browser check: selecting an example fills quick add without creating an entry. |
| S53 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Duplicate" opened "Plan the trip (copy)" with 'Copied "Plan the trip".' |
| S54 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Improve wording" on "Pay rent" suggested "Make monthly rent payment" (0.8 s); "Use it" filled the field; without a key "Not available right now." |
| S46 | Pass (tests) | Tests cover the header row, the check dot as the Done/Undo button, every row state, actions and bulk checkbox, the four pills with their counts and kept search/tag/sort, the phone rules and done-title contrast. Headless Edge with sample data in a temporary database (2026-12-04): light and dark at 1280 px and 390 px, no horizontal scrolling, 44 px check dot on the phone. Click through by a person still to do. |
| S47 | Pass | tests/test_greeting.py covers morning/afternoon/evening at the hour edges, the label "Fri · 4 Dec · 2 of 5 done" (overdue counts as left, done undated counts as done, tomorrow and undated open entries do not count), one in the singular, "Nothing left today.", digits above ten, and the greeting only on Today with the S44 line not repeated. Browser check (Chrome, 1280 px, light): "Good afternoon. Two things left today." with "Fri · 4 Dec · 2 of 4 done". |
| S48 | Pass | tests/test_band.py covers 60 slabs, `aria-hidden` with nothing focusable, the band under the header on the list, review and backup pages, no animation under reduced motion, hidden on phones, and no JavaScript. Browser check (Chrome, 1280 px, light and dark): the band turns; with `--force-prefers-reduced-motion` it stands still. |
| S55 | Pass | tests/test_dashboard.py: Today uses the dashboard (a search on Today does not), the three columns in order, no list tools, the band moved into the voice panel, rows for today, overdue and done today in time order with "09:00" / "Done" / "Overdue" / "—", the check dot returning to Today, the empty message, nav starting with Today, and "+ New note" opening the form with the note field focused. Browser check (Chrome, sample data as in design B): 1440 px light and dark match screen B; at 500 px the columns stack. |
| S56 | Pass | tests/test_dashboard.py: the two newest open, unpinned entries with a note, labels "meeting · 10:30", "Note · Yesterday" and "Note · 1 Dec", the newest pinned entry as the dark card, links to the edit page, the empty message. |
| S57 | Pass (tests) | tests/test_dashboard.py: the voice form posts to quick add with the CSRF token and `next`, the fallback note, the status and microphone-blocked texts, the wave turning slowly, faster while listening, and still under reduced motion, and a posted sentence coming back to Today. Speaking into a real microphone is still to do by a person (headless Chrome has no microphone). |
| S58 | Pass | tests/test_ux.py: no `prefers-color-scheme` rule, dark tokens under `:root[data-theme="dark"]`, the header button and the saved choice; contrast tests check both token sets. Browser check (Chrome with the system in dark mode): the page is light; clicking "Dark" turns it dark and it stays dark after a reload, the button then says "Light". |
| S59 | Pass | tests/test_upcoming_board.py: board vs list (search), seven cards from tomorrow with counts, rows in time order, "Free" days, heading and range, no list tools, "+ New todo" focuses the title, the dot marks done and returns to Upcoming. Browser check (Chrome, 1440 px, light and dark, sample data). |
| S60 | Pass | tests/test_rows.py: header Task / List / Due, the B2 column grid, every state still shown (High, AI suggested, Overdue, steps, Pinned, tags, Unpin), the actions in the "⋯" menu with the select box in the row, phone rows on two lines; test_overdue.py reads the new title link. Browser check (Chrome, sample data as in B2, 1440 px and 500 px): one-line rows, Overdue / Tomorrow / Mon / Done labels, the menu opens with Pin, Edit, Suggest steps, Delete; ticking a box shows the bulk bar and all boxes. |
| S61 | Pass | tests/test_dashboard.py: no "Backup" on the page and /backup/ is 404; from Today, Upcoming, All todos and a search, the nav links are /?when=today, /?show=all and /?when=upcoming. test_backup.py removed with the feature; test_band.py and test_security.py no longer list the backup URLs. |
| S62 | Pass | tests/test_calendar.py (21): Mon-Sun grid of 31 days with neighbouring days dimmed, time order, today marked, 3 per day then "+2 more", done and overdue marks with screen-reader text, month pills, 9 invalid `month` values fall back, Edit returns to the month, empty-month message, nav order, POST refused. Browser check (Chrome, 12 sample todos, 1440 px light and dark): grid, "+2 more" opens in place, ‹ / Today / › work. Phone layout is S63. |
| S63 | Pass | tests/test_calendar.py (+11): phone agenda lists only days with todos plus today, in order, with Overdue / time / Undo; grid and agenda swap at 36 rem; agenda ticks return to the month; day links carry `due` and `next`; the add form opens with the date and focuses the title; 6 invalid `due` values give no date; saving returns to the calendar. Browser check (Chrome, 390 px and 1440 px): agenda cards, "Add for 12 Jan" fills 12.01.2027, focuses Title, Add returns to January. Found and fixed: "+ New note" / "+ New todo" never focused their field, because the jump to `#add-details` took the focus back; focus now waits for page load. |
| S64 | Pass | tests/test_ai.py (+6): all five prompts (quick add, summary, steps, todos in a note, wording) ask for English and no longer say "language of the" / "same language"; steps prompt asks for concrete actions. Real Gemini (gemini-2.5-flash, 2026-12-04): "shopping" gave English steps (before: French), German and French todos gave English steps, summary, todos and title |
| S27 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Plan my day" gave "AI not used; a simple plan was created." without a key and "Your day plan is ready." with one (0.9-1.1 s); "Clear plan" removed it. |
| S28 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): Today showed the entry due today and the overdue one but not one due in 2 days; Upcoming showed the one in 2 days but not 9 days ahead or overdue. |
| S35 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Let AI choose" for "Buy books for the statistics exam" saved High and tags exam, shopping, uni with "AI suggested" marks (0.7 s); without a key no marks. |
| S38 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): Done/Edit/Delete are read as "Done : Pay rent" etc. (accessibility tree), the three navs have their labels, action messages sit in role="status"; at 390 px the list does not scroll sideways. |
| S31 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): set Repeat to weekly on the edit page; the card showed "Repeats weekly"; Done created exactly one new open copy. |
| S32 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): "Pin" moved the entry to the top of the open entries. |
| S33 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): on /?show=open&sort=due, Done and Edit + Save both came back to the same filtered, sorted list. |
| S36 | Pass | Browser check (D11, 2026-12-04, real Chrome via Playwright, sample data in an isolated database, once without and once with a Gemini key, gemini-2.5-flash): a time without a date saved with today's date (team decision in decisions.md). |

### S45 — Tempo look

| Check | Result | Evidence |
|---|---|---|
| Automated suite | Pass | `uv run --no-project --with-requirements requirements.txt pytest` — 512 tests passed after integrating the latest `main`. |
| Django checks | Pass | `uv run --no-project --with-requirements requirements.txt python src\manage.py check` — no issues. |
| Whitespace | Pass | `git diff --check` — no whitespace errors. |
| Contrast | Pass | `--muted` on `--panel`: 5.65:1 in light mode and 8.47:1 in dark mode; white on `--accent`: 5.40:1. |
| 1280 px browser | Pass | Headless Edge checked list, edit, backup and weekly-review pages in light and dark modes; the rounded shell remained centered with no horizontal overflow. |
| 390 px browser | Pass | The same pages reflowed in light and dark modes with no horizontal overflow. All visible links, buttons, form controls and summaries measured at least 44 px; quick add stayed on one 52 px row. |
| Local fonts | Pass | Inter and Space Grotesk variable TTF files plus SIL OFL notices are under `src/entries/static/fonts/`; both loaded from local static URLs in browser checks, with system fallbacks declared. |

Screenshots: [`1280 px light list`](screenshots/s45-list-1280-light.png), [`1280 px dark list`](screenshots/s45-list-1280-dark.png), [`390 px light list`](screenshots/s45-list-390-light.png), [`390 px dark list`](screenshots/s45-list-390-dark.png), [`1280 px edit`](screenshots/s45-edit-1280-light.png), [`390 px edit`](screenshots/s45-edit-390-light.png), [`1280 px review`](screenshots/s45-review-1280-light.png), [`390 px review`](screenshots/s45-review-390-light.png).

## Known bugs and limitations

- Voice quick add depends on the browser's speech service: browsers without Google's service (for example Brave) show "Speech service not reachable" and the button cannot work there; use Chrome or Edge (S69).
- Steps saved by the AI before S65 count as typed steps, so "Suggest steps again" does not replace them; delete them once on the edit page.
- "On Friday", typed on a Friday, is read by the AI as today.
- The progress line counts entries that still exist: deleting a done entry (or Clear done) lowers it (S44).
- The free Gemini tier also refuses calls (ClientError) after about 10 calls in a minute; the app then shows its "not available" fallback, so wait a minute and try again.
- Gemini (free tier) often answers with a ServerError. The app then falls back (raw text, Medium priority, "summary not available"), but the AI features feel unreliable.
- An AI call can take up to 10 s (deadline in `ai.py`). Adding an entry with "Let AI choose" or no tags makes one call (up to 10 s), since S35 (#89); quick add makes one (up to 10 s), since D9 (#94).
- AI priority and tags are not suggested on the edit page. When quick add cannot read the text, it saves it as-is and asks for no suggestions.
- Quick add does not fill the note.
- Title, note and quick-add text are sent to Google when a key is configured.
- Live browser checks for S18, S21 and S22 still need a configured Gemini key; only their no-key fallback was checked in this environment.
