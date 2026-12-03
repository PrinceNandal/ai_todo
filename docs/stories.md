# Stories and task division

Source: [backlog.md](backlog.md) (agreed ranking) and [architecture.md](architecture.md) (model, URLs, AI contract).
Each story is one GitHub issue, one branch (`feature/F<id>-<name>`) and one pull request that says `Closes #<issue>`.
Full acceptance criteria are checkboxes in each issue; the short version is below.

**Team:** Prince Nandal, Vismay S Raj, Anush P Ashok. We work on one laptop (mob programming): the **owner is the driver** who types for that story, the other two navigate and review. Every commit credits the other two as co-authors.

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
| S27 Plan my day (AI) | [#78](https://github.com/PrinceNandal/ai_todo/issues/78) | F28 | 3 | Prince | AI picks up to 3 open entries for today with a reason; simple plan without AI |
| S28 Today and Upcoming views | [#79](https://github.com/PrinceNandal/ai_todo/issues/79) | F29 | 2 | Prince | `?when=today` (due today or overdue), `?when=upcoming` (next 7 days), work with search and sort |
| S29 Subtasks | [#80](https://github.com/PrinceNandal/ai_todo/issues/80) | F30 | 5 | Anush | Subtask model; add, tick, delete on the edit page; progress "2/4" in the list |
| S30 AI breaks a task into steps | [#81](https://github.com/PrinceNandal/ai_todo/issues/81) | F31 | 3 | Anush | "Suggest steps" saves 2-6 AI steps as subtasks; nothing saved on failure; after S29 |
| S31 Recurring todos | [#82](https://github.com/PrinceNandal/ai_todo/issues/82) | F32 | 3 | Vismay | Daily/weekly/monthly; done creates the next entry once; needs a due date |
| S32 Pin important entries | [#83](https://github.com/PrinceNandal/ai_todo/issues/83) | F33 | 1 | Vismay | Pinned open entries first in every sort; POST only |

S29, S31 and S32 each add a migration: whoever opens a PR second pulls main and runs `makemigrations` again. S30 merges after S29.

## Ownership summary

| Person | Stories | Points |
|---|---|---|
| Prince | S1, S4, S8, S10, S11, S14, S17, S19, S20, S25, S26, S27, S28 | 32 |
| Vismay | S2, S5, S7, S15, S23, S31, S32 (+ D1 testing, D4 backlog status, D7 browser checks, S24 sync and browser check) | 16 |
| Anush | S3, S6, S9, S12, S13, S16, S18, S21, S22, S24, S29, S30 | 31 |
