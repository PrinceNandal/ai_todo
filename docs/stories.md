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

## Later (no issue yet; pick in backlog rank order if time allows)

F14 search, F11 sort, F13 tags, F16 auto tags.

## Ownership summary

| Person | Stories | Points |
|---|---|---|
| Prince | S1, S4, S8, S10, S11, S14 | 13 |
| Vismay | S2, S5, S7 (+ D1 testing doc) | 9 |
| Anush | S3, S6, S9, S12, S13 | 11 |
