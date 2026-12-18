# Stories and task division

Source: [backlog.md](backlog.md) (agreed ranking) and [architecture.md](architecture.md) (model, URLs, AI contract).
Each story is one GitHub issue, one branch (`feature/F<id>-<name>`) and one pull request that says `Closes #<issue>`.
Full acceptance criteria are checkboxes in each issue; the short version is below.

**Team:** Prince Nandal, Vismay S Raj, Anush P Ashok, and Joshua Thomas K (joined 2026-12-04). We work on one laptop (mob programming): the **owner is the driver** who types for that story, and the others navigate and review. Every commit credits the others as co-authors.

## MVP (must be done): 11 points

| Story | Issue | Backlog | Pts | Owner | When | Done when |
|---|---|---|---|---|---|---|
| S1 Project skeleton runs locally | [#2](https://github.com/PrinceNandal/ai_todo/issues/2) | F6 | 3 | Prince | Day 1 | Fresh clone runs with the README steps; `pytest` passes a smoke test |
| S2 Entry model stored in SQLite | [#3](https://github.com/PrinceNandal/ai_todo/issues/3) | F4 | 2 | Vismay | Sprint 1 | Fields as in architecture; migration applies; visible in admin |
| S3 Add an entry | [#4](https://github.com/PrinceNandal/ai_todo/issues/4) | F1 | 2 | Anush | Sprint 1 | Form saves title + optional note; empty title shows an error |
| S4 List saved entries on start | [#5](https://github.com/PrinceNandal/ai_todo/issues/5) | F2, F5 | 2 | Prince | Sprint 1 | `/` lists all entries, open first; still there after a restart |
| S5 Mark an entry done and undo | [#6](https://github.com/PrinceNandal/ai_todo/issues/6) | F3 | 2 | Vismay | Sprint 1 | POST toggle flips done; done entries look different; persists |

Order: S1 → S2 → S3 / S4 → S5 (S3 and S4 both need S2 only).

## AI (Sprint 2, only if the MVP works): 8 points

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S6 AI client with safe fallback | [#7](https://github.com/PrinceNandal/ai_todo/issues/7) | F19 | 3 | Anush | `ai.py` returns parsed data or `None`; never crashes; tests mock Gemini |
| S7 Natural-language quick add | [#8](https://github.com/PrinceNandal/ai_todo/issues/8) | F15 | 5 | Vismay | "shopping tomorrow at 4 p.m." becomes an entry due tomorrow 16:00; without AI the raw text is saved |

## Extra stories (added 2026-12-03, next in backlog rank order)

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S8 Delete an entry | [#14](https://github.com/PrinceNandal/ai_todo/issues/14) | F8 | 1 | Prince | POST delete with a confirm; GET deletes nothing |
| S9 Due date and time in the add form | [#15](https://github.com/PrinceNandal/ai_todo/issues/15) | F9 | 2 | Anush | Optional date and time pickers; values saved and shown |
| S10 Edit an entry | [#16](https://github.com/PrinceNandal/ai_todo/issues/16) | F7 | 2 | Prince | Prefilled form saves changes; empty title changes nothing |
| S11 Filter open / done / all | [#21](https://github.com/PrinceNandal/ai_todo/issues/21) | F10 | 2 | Prince | Three filter links; unknown value shows all (after S5) |
| S12 Priority in the form | [#22](https://github.com/PrinceNandal/ai_todo/issues/22) | F12 | 2 | Anush | Select low/medium/high, default medium; high marked in list |
| S13 AI suggested priority | [#23](https://github.com/PrinceNandal/ai_todo/issues/23) | F18 | 2 | Anush | AI suggests only when the user kept the default; failure keeps medium |
| S14 AI summary of long notes | [#24](https://github.com/PrinceNandal/ai_todo/issues/24) | F17 | 3 | Prince | Stored summary for long notes; failure changes nothing (stretch) |

Docs tasks: D1 `docs/testing.md` ([#25](https://github.com/PrinceNandal/ai_todo/issues/25), Vismay), D2 `docs/ai-reflection.md` ([#26](https://github.com/PrinceNandal/ai_todo/issues/26), everyone writes their own section).

## Round 3 (added 2026-12-03 after S1-S14 were all merged)

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S15 Search by text | [#40](https://github.com/PrinceNandal/ai_todo/issues/40) | F14 | 2 | Vismay | `/?q=word` finds title or note, ignores case, works with the filter |
| S16 Sort by due date or newest | [#41](https://github.com/PrinceNandal/ai_todo/issues/41) | F11 | 2 | Anush | `/?sort=due`, entries without a date last; merge after S15 |
| S17 Manual tags | [#42](https://github.com/PrinceNandal/ai_todo/issues/42) | F13 | 5 | Prince | Comma-separated tags saved, shown, clickable filter |
| S18 AI automatic tags | [#43](https://github.com/PrinceNandal/ai_todo/issues/43) | F16 | 3 | Anush | AI tags only when the user typed none; failure saves without tags |

Docs tasks: D3 `docs/retro.md` ([#44](https://github.com/PrinceNandal/ai_todo/issues/44), everyone), D4 final status in `docs/backlog.md` ([#45](https://github.com/PrinceNandal/ai_todo/issues/45), Vismay).

With these, every backlog feature (F1-F19) has a story.

## Round 4: next version (added 2026-12-03 after S1-S18 were all merged)

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S19 Retry on Gemini server error | [#53](https://github.com/PrinceNandal/ai_todo/issues/53) | F20 | 2 | Prince | One retry on 5xx only, still within 10 s |
| S20 Highlight overdue entries | [#54](https://github.com/PrinceNandal/ai_todo/issues/54) | F21 | 2 | Prince | Open entries past their due date/time marked Overdue |
| S21 Quick add suggests priority and tags | [#55](https://github.com/PrinceNandal/ai_todo/issues/55) | F22 | 3 | Anush | Quick add uses both suggestions, each with its own fallback |
| S22 Show which values the AI chose | [#56](https://github.com/PrinceNandal/ai_todo/issues/56) | F23 | 2 | Anush | "AI" mark on AI priority/tags, removed after editing |
| S23 Counts in the filter links | [#57](https://github.com/PrinceNandal/ai_todo/issues/57) | F24 | 1 | Vismay | "Open (3)", "Done (2)", "All (5)" |
| S24 Clear all done entries | [#58](https://github.com/PrinceNandal/ai_todo/issues/58) | F25 | 2 | Anush (assigned to Vismay; built by Anush, synced and browser-checked by Vismay in PR #67) | POST with confirm deletes only done entries |
| S25 Cleaner, friendlier UI | [#73](https://github.com/PrinceNandal/ai_todo/issues/73) | F26 | 3 | Prince | Cards, real buttons, tab-style filters, coloured badges, works on a phone; CSS only |
| S26 UX fixes from Sally's review | [#75](https://github.com/PrinceNandal/ai_todo/issues/75) | F27 | 2 | Prince | No double submit during AI calls, readable done entries, visible focus, 44 px touch targets, search count and clear link |

Docs task: D5 README with Claude Code and AI setup ([#59](https://github.com/PrinceNandal/ai_todo/issues/59), Prince). Merge order for list.html: S20, then S23, then S24.

Finishing tasks (added 2026-12-03): D6 testing rows for S15-S17, S19, S20, S23 ([#68](https://github.com/PrinceNandal/ai_todo/issues/68), Prince); D7 browser click-through of the remaining stories ([#69](https://github.com/PrinceNandal/ai_todo/issues/69), Vismay); D8 final status and v1.0.0 release ([#70](https://github.com/PrinceNandal/ai_todo/issues/70), Prince, after S24 and D7).

## Round 5: common todo features and AI extras (added 2026-12-03, build on 4 Dec)

Picked by the team after S1-S26 were done: four features most todo apps have, and two AI features that make our app different.

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S27 Plan my day (AI) | [#78](https://github.com/PrinceNandal/ai_todo/issues/78) | F28 | 3 | Vismay (was Prince) | AI picks up to 3 open entries for today with a reason; simple plan without AI |
| S28 Today and Upcoming views | [#79](https://github.com/PrinceNandal/ai_todo/issues/79) | F29 | 2 | Vismay (was Prince) | `?when=today` (due today or overdue), `?when=upcoming` (next 7 days), work with search and sort |
| S29 Subtasks | [#80](https://github.com/PrinceNandal/ai_todo/issues/80) | F30 | 5 | Anush | Subtask model; add, tick, delete on the edit page; progress "2/4" in the list |
| S30 AI breaks a task into steps | [#81](https://github.com/PrinceNandal/ai_todo/issues/81) | F31 | 3 | Anush | "Suggest steps" saves 2-6 AI steps as subtasks; nothing saved on failure; after S29 |
| S31 Recurring todos | [#82](https://github.com/PrinceNandal/ai_todo/issues/82) | F32 | 3 | Vismay | Daily/weekly/monthly; done creates the next entry once; needs a due date |
| S32 Pin important entries | [#83](https://github.com/PrinceNandal/ai_todo/issues/83) | F33 | 1 | Vismay | Pinned open entries first in every sort; POST only |

S29, S31 and S32 each add a migration: whoever opens a PR second pulls main and runs `makemigrations` again. S30 merges after S29.

## Round 6: fixes from the three-agent review (added 2026-12-04)

Three BMAD agents (Sally UX, Winston architect, Quinn QA) each reviewed the whole app, UI first, then argued over each other's findings. Only the findings that survived the debate became stories. Rejected in the debate: soft delete with undo, inline Keep/Undo on the AI badge, timezone change, cleanup of unused tags.

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S33 Keep filter, search and sort after every action | [#87](https://github.com/PrinceNandal/ai_todo/issues/87) | F34 | 3 | Vismay | Every action returns to the same filtered view; unsafe `next` falls back to the list |
| S34 Quick add shows what the AI did | [#88](https://github.com/PrinceNandal/ai_todo/issues/88) | F35 | 3 | Anush | Success message names what the AI set; typed text kept in the note; past AI dates dropped |
| S35 The user's priority always wins | [#89](https://github.com/PrinceNandal/ai_todo/issues/89) | F36 | 3 | Prince | "Let AI choose" option; an explicit Medium is never sent to the AI; one AI call on the add form |
| S36 Validate time without date and note length | [#90](https://github.com/PrinceNandal/ai_todo/issues/90) | F37 | 2 | Vismay | Time needs a date; note max 5000 characters |
| S37 Search finds umlauts and tags | [#91](https://github.com/PrinceNandal/ai_todo/issues/91) | F38 | 2 | Anush | "über" finds "Über"; tag names match; counts follow the search |
| S38 Accessible buttons and messages | [#92](https://github.com/PrinceNandal/ai_todo/issues/92) | F39 | 2 | Prince | Card buttons name their entry; navs labelled; every action shows a message; AI mark explained on the page |
| S39 Clearer colours, Clear done, delete confirm | [#93](https://github.com/PrinceNandal/ai_todo/issues/93) | F40 | 2 | Joshua | Red only for overdue; Medium chip gone; delete confirm names the entry; fits a phone |
| D9 One Gemini call per quick add | [#94](https://github.com/PrinceNandal/ai_todo/issues/94) | - | - | Prince | Quick add makes one call with thinking off (2.5-flash); docs updated |
| D10 CI runs pytest | [#95](https://github.com/PrinceNandal/ai_todo/issues/95) | - | - | Joshua | GitHub Actions runs `pytest -q` on every push and PR; required for `main` |

Merge order: D9 first, then S35 and S34 (both build on its one-call code). S33, S38 and S39 all change list.html, so they merge in that order. S37 merges after S33.

## Round 7: more UI and features (added 2026-12-04)

Added once D9, S35, S38, S29 and D10 were merged. Vismay still had four stories open (S31, S32, S33, S36), so the new ones go to Joshua and Anush.

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S40 Dark mode | [#105](https://github.com/PrinceNandal/ai_todo/issues/105) | F41 | 2 | Joshua | Colours are CSS variables; `prefers-color-scheme: dark` keeps everything readable |
| S41 Keyboard shortcuts | [#106](https://github.com/PrinceNandal/ai_todo/issues/106) | F42 | 1 | Joshua | `n` focuses quick add, `/` focuses search, `Esc` leaves the field |
| S42 First-run help | [#107](https://github.com/PrinceNandal/ai_todo/issues/107) | F43 | 1 | Joshua | An empty list shows three example quick adds that fill the field |
| S43 Select several entries | [#108](https://github.com/PrinceNandal/ai_todo/issues/108) | F44 | 3 | Anush | Checked entries marked done or deleted in one POST, with plural messages |
| S44 Progress line | [#109](https://github.com/PrinceNandal/ai_todo/issues/109) | F45 | 2 | Anush | `done_at` field; "Done today: 2 · This week: 7" |

Merge order: S40 and S42 after S39; S43 after S33. S44 adds a migration, so pull main and run `makemigrations` again if another migration lands first.

## Round 8: the Tempo design (added 2026-12-04)

From the shared design canvas "Cool UI Ideas", direction B. All values are in [design.md](design.md). Login, team page and voice are not taken (out of scope).

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S45 Tempo look: tokens, fonts, panel, header | [#117](https://github.com/PrinceNandal/ai_todo/issues/117) | F46 | 3 | Joshua | All colours are design.md variables; self-hosted fonts; pills; quick-add pill |
| S46 Todo list as Tempo rows | [#118](https://github.com/PrinceNandal/ai_todo/issues/118) | F47 | 3 | Anush | Rows with check dot, "Task · Tags · Due", filter pills All/Today/Upcoming/Done |
| S47 Today greeting and count | [#119](https://github.com/PrinceNandal/ai_todo/issues/119) | F48 | 2 | Prince (took it over from Vismay) | "Good afternoon. Three things left today." with the done count |
| S48 Decorative gradient band | [#120](https://github.com/PrinceNandal/ai_todo/issues/120) | F49 | 1 | Prince (took it over from Vismay) | CSS-only band, hidden from screen readers, still under reduced motion |
| S49 AI finds todos in a long note | [#121](https://github.com/PrinceNandal/ai_todo/issues/121) | F50 | 3 | Anush | One AI call lists 0-5 todos; "Add them" creates entries; nothing saved on failure |

**Merge order, so nothing breaks:**
1. S45 goes first: every other design story uses its variables.
2. Joshua owns base.html CSS: S45, then S39 (colours) and S40 (dark mode = overriding the variables), so only one person changes the shared CSS.
3. S33 (Vismay) before S46 and S47, because both change list.html.
4. Anush builds S43 (checkboxes on the rows) before S46 (the new rows), so both row changes are in one person's hands.
5. S47 and S48 after S45; S49 changes only the edit page and `ai.py` and can merge any time.

## Round 9: Prince and Anush (added 2026-12-04)

Vismay and Joshua get no new stories until their open ones are done (Vismay: S31, S32, S33, S36, S47, S48; Joshua: S39, S40, S41, S42, S45). New work goes to Prince and Anush. It stays out of base.html CSS and the list rows, so it does not collide with those open stories.

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S50 Snooze an entry | [#126](https://github.com/PrinceNandal/ai_todo/issues/126) | F51 | 2 | Prince | "Tomorrow" and "Next week" on the edit page move the due date in one click |
| S51 AI weekly review page | [#127](https://github.com/PrinceNandal/ai_todo/issues/127) | F52 | 3 | Anush | `/review/` lists the week; one AI call writes 2-4 sentences; lists still show without AI |
| D11 Browser check after v1.0.0 | [#128](https://github.com/PrinceNandal/ai_todo/issues/128) | - | - | Prince | testing.md rows for S27-S30, S34, S35, S38, S44, S49 checked in the browser; then v1.1.0 |

## Round 10: independent work for Prince and Anush (added 2026-12-04)

None of these touch base.html CSS, the list rows or toolbar, or the list redirects, so they need nothing from Vismay's or Joshua's open stories. S50, S53 and S54 all add a button to the edit page: whoever merges second pulls main first.

| Story | Issue | Backlog | Pts | Owner | Done when |
|---|---|---|---|---|---|
| S52 Backup: export and import JSON | [#130](https://github.com/PrinceNandal/ai_todo/issues/130) | F53 | 3 | Prince | `/backup/` downloads all entries; import adds them in one transaction; round trip test |
| D12 Security and settings check | [#131](https://github.com/PrinceNandal/ai_todo/issues/131) | - | - | Prince | `check --deploy` reviewed; CSRF, redirects, escaping checked; Security section in architecture.md |
| D13 Test coverage in CI | [#133](https://github.com/PrinceNandal/ai_todo/issues/133) | - | - | Prince | CI prints coverage; gaps under 80 % get tests |
| S53 Duplicate an entry | [#134](https://github.com/PrinceNandal/ai_todo/issues/134) | F54 | 1 | Anush | "Duplicate" copies title, note, priority, tags, steps; the copy is open, without a date |
| S54 AI: improve the wording of a title | [#135](https://github.com/PrinceNandal/ai_todo/issues/135) | F55 | 2 | Anush | One AI call suggests a clearer title; "Use it" or "Keep mine" |

## Round 9: Today dashboard exactly as design B (2026-12-04)

Prince asked for the Today view to look exactly like screen B of "Cool UI Ideas". All three stories are Prince's.

| Story | Issue | Feature | Points | Owner | Done when |
|---|---|---|---|---|---|
| S55 Today dashboard: three columns | [#159](https://github.com/PrinceNandal/ai_todo/issues/159) | F56 | 3 | Prince | Greeting, "+ New note", then Todos · voice panel · Recent notes; compact rows with time; nav starts with Today |
| S56 Recent notes column | [#160](https://github.com/PrinceNandal/ai_todo/issues/160) | F57 | 2 | Prince | Two newest open entries with a note as cards ("Meeting · 10:30"), the newest pinned entry as a dark card |
| S57 Voice quick add: hold to talk | [#161](https://github.com/PrinceNandal/ai_todo/issues/161) | F58 | 3 | Prince | Hold the button, speak, release: the sentence goes through quick add; fallback text without speech recognition |
| S58 Light by default, dark as a switch | [#163](https://github.com/PrinceNandal/ai_todo/issues/163) | F59 | 1 | Prince | Light whatever the system setting; a header "Dark"/"Light" button, kept in the browser |
| S59 Upcoming as a 7-day board | [#164](https://github.com/PrinceNandal/ai_todo/issues/164) | F60 | 2 | Prince | Heading, "+ New todo", one card per day from tomorrow with rows and times; empty days say "Free" |
| S60 All todos as design B2 | [#166](https://github.com/PrinceNandal/ai_todo/issues/166) | F61 | 3 | Prince | One-line rows (dot · Task · List · Due · ⋯), actions in the row menu, select on hover, rainbow band as B2 |
| S61 Remove backup; fix All todos link | [#168](https://github.com/PrinceNandal/ai_todo/issues/168) | F62 | 2 | Prince | Backup page, download, import and footer link removed with their code; header nav links no longer keep the current filter, so All todos works from Today |
| S62 Calendar month grid | [#170](https://github.com/PrinceNandal/ai_todo/issues/170) | F63 | 3 | Prince | `/calendar/` shows the month Mon-Sun with each day's todos in time order (3, then "+N more"), today marked, done crossed out, overdue red; ‹ / Today / › move months; titles open Edit and come back (epic E05, [epics.md](epics.md)) |
| S63 Calendar on phones and add for a day | [#171](https://github.com/PrinceNandal/ai_todo/issues/171) | F63 | 2 | Prince | Phones get an agenda of days; a day number opens the add form with that date (after S62) |
| S64 AI answers only in English | [#178](https://github.com/PrinceNandal/ai_todo/issues/178) | F64 | 1 | Prince | Every AI prompt asks for English; steps fit the todo (bug: French steps for "shopping") |
| S65 Redo AI steps | [#180](https://github.com/PrinceNandal/ai_todo/issues/180) | F65 | 2 | Prince | "Suggest steps again" replaces steps the AI wrote; steps typed by the user are never replaced |
| S66 Date tests freeze the clock | [#181](https://github.com/PrinceNandal/ai_todo/issues/181) | F66 | 1 | Prince | Tests freeze `now()` as well as `localdate()`, so they pass on any date |
| S67 Impossible date in quick add | [#184](https://github.com/PrinceNandal/ai_todo/issues/184) | F67 | 1 | Prince | "31 February" gives no date and a message, not 28 February |
| S68 Voice: tap to talk | [#186](https://github.com/PrinceNandal/ai_todo/issues/186) | F68 | 2 | Prince | One tap starts, the next stops; label and `aria-pressed` follow |
| S69 Voice errors | [#190](https://github.com/PrinceNandal/ai_todo/issues/190) | F69 | 1 | Prince | Each speech error code has its own message; language en-US |

## Ownership summary

| Person | Stories | Points |
|---|---|---|
| Prince | S1, S4, S8, S10, S11, S14, S17, S19, S20, S25, S26, S35, S38, S50, S52, S47, S48, S55, S56, S57, S58, S59, S60, S61, S62, S63, S64 (+ D8, D9, D11, D12, D13) | 62 |
| Vismay | S2, S5, S7, S15, S23, S31, S32 (+ D1 testing, D4 backlog status, D7 browser checks, S24 sync and browser check), S27, S28 (took them over from Prince), S33, S36 | 26 |
| Anush | S3, S6, S9, S12, S13, S16, S18, S21, S22, S24, S29, S30, S34, S37, S43, S44, S46, S49, S51, S53, S54 | 53 |
| Joshua | S39, S40, S41, S42, S45 (+ D10 CI) | 9 |
