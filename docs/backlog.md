# Backlog

Notes & Todos web app: single user, no login, one list of entries (a todo with an optional longer note).

Value: 1 (low) to 5 (high). Points: 1, 2, 3, 5, 8, 13 (split anything above 8). Rank: 1 = build first.

> **Status: agreed by the team on 2026-12-03** (analyst agent proposed, team accepted without changes).
> Assumptions: Django or a similar framework with an ORM; 1 point is about 30 minutes for one person with AI help.
> Capacity: 3 people (4 since 2026-12-04) on one laptop (mob programming), about 4-5 points per 105-minute sprint. Plan: skeleton (F6) on Day 1, rest of the MVP in Sprint 1, F19 + F15 in Sprint 2 if the MVP is done.

## Features

| Rank | ID | Feature | Source | Value | Points | Final status |
|---|---|---|---|---|---|---|
| **Must (MVP): 11 points** | | | | | | |
| 1 | F6 | Runs locally in the browser: project skeleton, base page | Handout: web app | 5 | 3 | done (merged) — [PR #10](https://github.com/PrinceNandal/ai_todo/pull/10) |
| 2 | F4 | Store entries in a database (entry model + migration) | Handout: persistent storage | 5 | 2 | done (merged) — [PR #11](https://github.com/PrinceNandal/ai_todo/pull/11) |
| 3 | F1 | Add an entry: title, optional note text | Handout: input | 5 | 2 | done (merged) — [PR #12](https://github.com/PrinceNandal/ai_todo/pull/12) |
| 4 | F2 | List all entries on the home page | Handout: list | 5 | 1 | done (merged) — [PR #18](https://github.com/PrinceNandal/ai_todo/pull/18) |
| 5 | F5 | Saved entries shown automatically when the app starts | Handout: shown on start | 5 | 1 | done (merged) — [PR #18](https://github.com/PrinceNandal/ai_todo/pull/18) |
| 6 | F3 | Mark an entry as done (and undo) | Handout: mark as done | 5 | 2 | done (merged) — [PR #28](https://github.com/PrinceNandal/ai_todo/pull/28) |
| **Should: 18 points** | | | | | | |
| 7 | F8 | Delete an entry | Team | 4 | 1 | done (merged) — [PR #19](https://github.com/PrinceNandal/ai_todo/pull/19) |
| 8 | F9 | Due date and time on an entry | Team (needed by F15) | 4 | 2 | done (merged) — [PR #20](https://github.com/PrinceNandal/ai_todo/pull/20) |
| 9 | F7 | Edit an entry | Team | 3 | 2 | done (merged) — [PR #30](https://github.com/PrinceNandal/ai_todo/pull/30) |
| 10 | F10 | Filter: open / done / all | Team | 3 | 2 | done (merged) — [PR #32](https://github.com/PrinceNandal/ai_todo/pull/32) |
| 11 | F12 | Priority: low / medium / high | Team (needed by F18) | 3 | 2 | done (merged) — [PR #29](https://github.com/PrinceNandal/ai_todo/pull/29) |
| 16 | F14 | Search entries by text | Team | 2 | 2 | done (merged) — [PR #49](https://github.com/PrinceNandal/ai_todo/pull/49) |
| 17 | F11 | Sort by due date or creation date | Team | 2 | 2 | done (merged) — [PR #47](https://github.com/PrinceNandal/ai_todo/pull/47) |
| 18 | F13 | Manual tags | Team (needed by F16) | 2 | 5 | done (merged) — [PR #48](https://github.com/PrinceNandal/ai_todo/pull/48) |
| **Bonus: AI: 16 points** | | | | | | |
| 12 | F19 | AI client: Gemini call, key from `.env`, fallback when missing or failing | Split from F15 (shared by F15-F18) | 3 | 3 | done (merged) — [PR #13](https://github.com/PrinceNandal/ai_todo/pull/13) |
| 13 | F15 | Natural-language quick add: "shopping tomorrow at 4 p.m." becomes an entry with title, date and time | Handout: AI example | 4 | 5 | done (merged) — [PR #35](https://github.com/PrinceNandal/ai_todo/pull/35) |
| 14 | F17 | Summary of a long note | Handout: AI idea | 3 | 3 | done (merged) — [PR #34](https://github.com/PrinceNandal/ai_todo/pull/34) |
| 15 | F18 | Suggested priority | Handout: AI idea | 2 | 2 | done (merged) — [PR #33](https://github.com/PrinceNandal/ai_todo/pull/33) |
| 19 | F16 | Automatic tags | Handout: AI idea | 2 | 3 | done (merged) — [PR #51](https://github.com/PrinceNandal/ai_todo/pull/51) |

| **Next version (added 2026-12-03 after F1-F19 were done; from the retro and known limitations)** | | | | | | |
| 20 | F20 | Retry once on a Gemini server error | Retro / testing.md | 3 | 2 | done (merged) — [PR #63](https://github.com/PrinceNandal/ai_todo/pull/63) |
| 21 | F21 | Highlight overdue entries | Team | 3 | 2 | done (merged) — [PR #61](https://github.com/PrinceNandal/ai_todo/pull/61) |
| 22 | F22 | Quick add also suggests priority and tags | testing.md limitation | 3 | 3 | done (merged) — [PR #62](https://github.com/PrinceNandal/ai_todo/pull/62) |
| 23 | F23 | Show which values the AI chose | Retro: undo an AI choice | 2 | 2 | done (merged) — [PR #64](https://github.com/PrinceNandal/ai_todo/pull/64) |
| 24 | F24 | Counts in the filter links | Team | 2 | 1 | done (merged) — [PR #66](https://github.com/PrinceNandal/ai_todo/pull/66) |
| 25 | F25 | Clear all done entries | Team | 2 | 2 | done (merged) — [PR #67](https://github.com/PrinceNandal/ai_todo/pull/67) |
| 26 | F26 | Cleaner, friendlier UI (cards, buttons, badges, phone layout) | Team: the plain page did not look inviting | 3 | 3 | done (merged) — [PR #74](https://github.com/PrinceNandal/ai_todo/pull/74) |
| 27 | F27 | UX fixes from the UX review (busy buttons, readable done entries, focus, touch size, search info) | BMAD UX designer (Sally) review | 3 | 2 | done (merged) — [PR #76](https://github.com/PrinceNandal/ai_todo/pull/76) |
| **Round 5 (added 2026-12-03; build on 4 Dec): common todo features and AI extras** | | | | | | |
| 28 | F28 | Plan my day: AI picks the top 3 open entries for today, with a reason | Team: unique AI feature | 5 | 3 | done (merged) — [PR #115](https://github.com/PrinceNandal/ai_todo/pull/115) |
| 29 | F29 | Today and Upcoming views | Team: common in todo apps | 4 | 2 | done (merged) — [PR #116](https://github.com/PrinceNandal/ai_todo/pull/116) |
| 30 | F30 | Subtasks (checklist inside an entry) | Team: common in todo apps | 4 | 5 | done (merged) — [PR #97](https://github.com/PrinceNandal/ai_todo/pull/97) |
| 31 | F31 | AI breaks a task into steps (subtasks) | Team: unique AI feature | 4 | 3 | done (merged) — [PR #98](https://github.com/PrinceNandal/ai_todo/pull/98) |
| 32 | F32 | Recurring todos (daily, weekly, monthly) | Team: common in todo apps | 4 | 3 | done (merged) — [PR #149](https://github.com/PrinceNandal/ai_todo/pull/149) |
| 33 | F33 | Pin important entries to the top | Team: common in todo apps | 3 | 1 | done (merged) — [PR #150](https://github.com/PrinceNandal/ai_todo/pull/150) |
| **Round 6 (added 2026-12-04): fixes from the three-agent review (Sally UX, Winston architect, Quinn QA)** | | | | | | |
| 34 | F34 | Keep filter, search and sort after every action | Review: all three ranked it #1 | 5 | 3 | done (merged) — [PR #151](https://github.com/PrinceNandal/ai_todo/pull/151) |
| 35 | F35 | Quick add shows what the AI did and keeps the typed text | Review: Sally, Winston | 4 | 3 | done (merged) — [PR #101](https://github.com/PrinceNandal/ai_todo/pull/101) |
| 36 | F36 | The user's own priority always wins; one AI call on the add form | Review: Winston, Quinn | 4 | 3 | done (merged) — [PR #100](https://github.com/PrinceNandal/ai_todo/pull/100) |
| 37 | F37 | Validate time without date and note length | Review: Sally, Quinn | 3 | 2 | done (merged) — [PR #152](https://github.com/PrinceNandal/ai_todo/pull/152) |
| 38 | F38 | Search finds umlauts and tags; counts follow the search | Review: Winston, Quinn | 3 | 2 | done (merged) — [PR #102](https://github.com/PrinceNandal/ai_todo/pull/102) |
| 39 | F39 | Accessible buttons, announced messages, visible AI meaning | Review: Sally | 3 | 2 | done (merged) — [PR #103](https://github.com/PrinceNandal/ai_todo/pull/103) |
| 40 | F40 | Clearer colours, Clear done and delete confirm | Review: Sally | 2 | 2 | done (merged) — [PR #143](https://github.com/PrinceNandal/ai_todo/pull/143) |
| **Round 7 (added 2026-12-04): more UI and features** | | | | | | |
| 41 | F41 | Dark mode (follows the system setting) | Team: common in todo apps | 3 | 2 | done (merged) — [PR #143](https://github.com/PrinceNandal/ai_todo/pull/143) |
| 42 | F42 | Keyboard shortcuts: n for quick add, / for search | Team | 2 | 1 | done (merged) — [PR #143](https://github.com/PrinceNandal/ai_todo/pull/143) |
| 43 | F43 | First-run help with example quick adds | Team: new users miss quick add | 3 | 1 | done (merged) — [PR #143](https://github.com/PrinceNandal/ai_todo/pull/143) |
| 44 | F44 | Select several entries: done or delete at once | Team: common in todo apps | 3 | 3 | done (merged) — [PR #111](https://github.com/PrinceNandal/ai_todo/pull/111) |
| 45 | F45 | Progress line: done today and this week | Team | 2 | 2 | done (merged) — [PR #110](https://github.com/PrinceNandal/ai_todo/pull/110) |
| **Round 8 (added 2026-12-04): the Tempo design ([design.md](design.md))** | | | | | | |
| 46 | F46 | Tempo look: tokens, fonts, panel and header | Design B | 4 | 3 | done (merged) — [PR #155](https://github.com/PrinceNandal/ai_todo/pull/155) |
| 47 | F47 | Todo list as Tempo rows with a check dot | Design B2 | 4 | 3 | done (merged) — [PR #156](https://github.com/PrinceNandal/ai_todo/pull/156) |
| 48 | F48 | Today greeting and count | Design B | 3 | 2 | done (merged) — [PR #157](https://github.com/PrinceNandal/ai_todo/pull/157) |
| 49 | F49 | Decorative gradient band | Design B | 2 | 1 | done (merged) — [PR #158](https://github.com/PrinceNandal/ai_todo/pull/158) |
| 50 | F50 | AI finds todos in a long note | Design B3 | 4 | 3 | done (merged) — [PR #124](https://github.com/PrinceNandal/ai_todo/pull/124) |
| **Round 9 (added 2026-12-04): Prince and Anush while Vismay and Joshua finish** | | | | | | |
| 51 | F51 | Snooze an entry: tomorrow or next week | Team: overdue entries stay red | 3 | 2 | done (merged) — [PR #140](https://github.com/PrinceNandal/ai_todo/pull/140) |
| 52 | F52 | AI weekly review page | Team: AI looks back on the week | 3 | 3 | done (merged) — [PR #132](https://github.com/PrinceNandal/ai_todo/pull/132) |
| **Round 10 (added 2026-12-04): independent of Vismay's and Joshua's open stories** | | | | | | |
| 53 | F53 | Backup: export and import all entries as JSON | Team: data lives in one file | 3 | 3 | done (merged) — [PR #141](https://github.com/PrinceNandal/ai_todo/pull/141) |
| 54 | F54 | Duplicate an entry | Team | 2 | 1 | done (merged) — [PR #137](https://github.com/PrinceNandal/ai_todo/pull/137) |
| 55 | F55 | AI: improve the wording of a title | Team: quick-add titles can be clumsy | 2 | 2 | done (merged) — [PR #139](https://github.com/PrinceNandal/ai_todo/pull/139) |
| 56 | F56 | Today dashboard: three columns as in design B | Prince: "exactly like this" | 4 | 3 | done (merged) — [PR #162](https://github.com/PrinceNandal/ai_todo/pull/162) |
| 57 | F57 | Recent notes column on the Today dashboard | Design B | 3 | 2 | done (merged) — [PR #162](https://github.com/PrinceNandal/ai_todo/pull/162) |
| 58 | F58 | Voice quick add: hold to talk (changed to tap to talk in F68) | Design B (voice was out of scope until 2026-12-04) | 3 | 3 | done (merged) — [PR #162](https://github.com/PrinceNandal/ai_todo/pull/162) |
| 59 | F59 | Light theme by default, dark as a header switch | Prince: the app was black on his Mac in dark mode | 3 | 1 | done (merged) — [PR #165](https://github.com/PrinceNandal/ai_todo/pull/165) |
| 60 | F60 | Upcoming as a 7-day board in the Today style | Prince: "re design the upcoming section too" | 3 | 2 | done (merged) — [PR #165](https://github.com/PrinceNandal/ai_todo/pull/165) |
| 61 | F61 | All todos as design B2: one-line rows, row menu, rainbow band | Prince: "re design all to do tab" | 3 | 3 | done (merged) — [PR #167](https://github.com/PrinceNandal/ai_todo/pull/167) |
| 62 | F62 | Remove backup; All todos nav link works from Today | Prince: "we dont need the back up link … in our code", "the clicks for all to do is not working" | 2 | 1 | done (merged) — [PR #169](https://github.com/PrinceNandal/ai_todo/pull/169) |
| 63 | F63 | Calendar month view (epic E05: S62 grid, S63 phones and add for a day) | Prince chose it from four proposed features; [PRD](prd.md#epic-map) | 4 | 5 | done (merged) — [PR #173](https://github.com/PrinceNandal/ai_todo/pull/173), [PR #176](https://github.com/PrinceNandal/ai_todo/pull/176) |
| 64 | F64 | AI answers only in English | Prince: "it shows some rubbish steps", "our app is only in english" | 1 | 1 | done (merged) — [PR #179](https://github.com/PrinceNandal/ai_todo/pull/179) |
| 65 | F65 | Old AI steps can be redone (they stayed French after F64) | Prince: "why is it showing the suggested in french" | 2 | 2 | done (merged) — [PR #182](https://github.com/PrinceNandal/ai_todo/pull/182) |
| 66 | F66 | Date tests freeze the clock (two tests failed after 4 Dec) | Found when running the app, 2026-12-18 | 1 | 1 | done (merged) — [PR #182](https://github.com/PrinceNandal/ai_todo/pull/182) |
| 67 | F67 | Quick add drops an impossible date (31 February) and says so | Found by probing the app with odd input | 1 | 1 | done (merged) — [PR #185](https://github.com/PrinceNandal/ai_todo/pull/185) |
| 68 | F68 | Voice quick add: tap to talk, tap to stop | Prince: "tap to speak not the hold button" | 2 | 2 | done (merged) — [PR #188](https://github.com/PrinceNandal/ai_todo/pull/188) |
| 69 | F69 | Voice errors say what went wrong | Prince: "voice does not work, try again" | 1 | 1 | done (merged) — [PR #191](https://github.com/PrinceNandal/ai_todo/pull/191); real speech needs a microphone: cause on Prince's machine not confirmed (likely `network` in Brave) |

**Total: 45 points** for F1-F19 (plus 17 points for F20-F27 and 17 points for F28-F33 and 17 points for F34-F40 and 9 points for F41-F45 and 12 points for F46-F50 and 5 points for F51-F52 and 6 points for F53-F55). Nothing is above 8. F15 was an 8 and is split into F19 + F15, because the AI plumbing is shared by all four AI features.

**Ranking rule:** the MVP comes first, then value per point, respecting dependencies (F9 before F15, F12 before F18, F13 before F16, F19 before any AI feature). The AI path (ranks 12-13) comes before low-value Should items because Sprint 2 on Day 2 is reserved for an AI feature.

**Final automated test run:** `pytest` on `main` for v1.0.0 (2026-12-04) — 302 passed; a fresh clone set up with the README steps starts and serves the list.

## Out of scope

User accounts and login, sharing, reminders and notifications, mobile app, deployment.

## Project requirements (from the handout; not features, but checked before submission)

- R1 `README.md` with run instructions (create venv, install, migrate, start server) and `requirements.txt`
- R2 Automated tests in `tests/`, plus `docs/testing.md` with acceptance checklist, results and known bugs
- R3 Docs: `architecture.md`, `stories.md`, `decisions.md`, `retro.md`, `ai-reflection.md` (every member contributes)
- R4 API keys only in `.env`; never commit `.env`, `.venv` or `db.sqlite3`
- R5 App works without an AI key (AI features fall back to a normal add)
- R6 One story = one branch = one pull request, reviewed by a teammate
- R7 Submit by Fri 18 Dec 2026, 23:59 on Moodle (ZIP with `.git`, or repo link); name all team members
