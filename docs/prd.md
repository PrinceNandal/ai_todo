---
title: "Notes & Todos: product requirements (PRD)"
template: prd
version: 1.4.0
status: final
created: 2026-12-04
updated: 2026-12-04
author: John (BMAD PM agent), for Prince Nandal
sources: [docs/product-brief.md, README.md, docs/backlog.md, docs/stories.md, docs/decisions.md, docs/architecture.md, src/entries/models.py]
---

# Notes & Todos: product requirements (PRD)

## Table of Contents

- [Problem and users](#problem-and-users): who it is for, why now
- [OKRs](#okrs): how the 1.0 submission is graded
- [Scope and non-goals](#scope-and-non-goals): in, later, never
- [Invariants](#invariants): rules every epic keeps
- [Shared nouns and seams](#shared-nouns-and-seams): Entry, Tag, Step; Gemini, browser speech
- [Journeys](#journeys): capture, plan the day, look ahead, review
- [Epic map](#epic-map): E01-E04 shipped, E05 calendar next
- [Deferred decisions and risks](#deferred-decisions-and-risks): open questions
- [Assumptions](#assumptions)

## Problem and users

Written for the team, the course grader and coding agents; it builds on the [product brief](product-brief.md), the [backlog](backlog.md), [stories](stories.md), [decisions](decisions.md) and [architecture](architecture.md). This is a **change to an existing product**: S1-S61 are merged, so the document records what exists as epics and adds one new epic.

**Problem.** A student's todos and quick thoughts end up in different places, and writing a todo with its date and time is slow enough that the date gets skipped and the todo forgotten. For the course, the grader must also be able to see, from the repository alone, why each feature exists and how the team worked.

**What this is.** A local, single-user Django web app: one list of entries (a todo with an optional note), reached through Today, Upcoming and All todos, with AI help that is optional and always has a fallback.

**Users.** *Primary:* a student organising their own week (the four team members first). *Secondary:* the course grader, who runs it from the README. *Non-users:* teams, shared households, anyone needing sync across devices.

**Why now.** Submission is **Fri 18 Dec 2026, 23:59**; the repository and its documents are the deliverable.

## OKRs

**Objective 1: a working app the grader can run and trust.**

| ID | Measure | Today | Passable | Good | Excellent | How measured, when | Epics |
|---|---|---|---|---|---|---|---|
| **OKR-1 — Runs from the README** | Fresh clone to running app with README steps | Works on the team laptop | Runs without a Gemini key | Runs with and without a key, on macOS and Windows | A teammate who did not build it does it in under 10 minutes | Fresh-clone check before tagging v1.0.0 | E01, E03 |
| **OKR-2 — Tests stay green** | `pytest` on `main` and in GitHub Actions | 529 passing | All pass at submission | All pass, every story has tests | Coverage ≥ 90 % (CI prints it, D13) | CI on every PR; final run on the v1.0.0 tag | all |

**Objective 2: daily use is fast.**

| ID | Measure | Today | Passable | Good | Excellent | How measured, when | Epics |
|---|---|---|---|---|---|---|---|
| **OKR-3 — Capture in one sentence** | A typed or spoken sentence becomes a dated todo | Works (one AI call, plain fallback) | Date and time right for "tomorrow 4pm" style sentences with a key | Also right for weekdays and "next week" | Voice to saved todo in under 5 s | Browser check in testing.md per release | E01, E03 |
| **OKR-4 — See any date at a glance** | Furthest day visible without searching | 7 days (Upcoming) | 7 days | Whole current month (E05) | Any month, one click per month | Browser check of E05 | E04, E05 |

**Objective 3: the process is visible.**

| ID | Measure | Today | Passable | Good | Excellent | How measured, when | Epics |
|---|---|---|---|---|---|---|---|
| **OKR-5 — Traceable work** | Backlog row → issue → PR → test row | Every S1-S61 story traced | Every merged story traced | Plus brief, PRD, UX spec, epic map in `docs/` | Each decision in decisions.md links its story | Read-through of `docs/` before submission | all |

**Counter-metrics.** *Story count* keeps OKR-5 honest: more stories is not better if tests or browser checks are skipped (OKR-2). *Feature count* keeps OKR-4 honest: E05 is cut rather than merged untested (see OQ-3).

## Scope and non-goals

- **In now (1.0):** E01-E04 as merged; E05 calendar month view; the four BMAD documents.
- **Later, and what would bring it in:** reminders while the app is open (a teammate keeps using the app daily); focus timer per todo (same); AI questions over your own entries (Gemini free tier stays reliable).
- **Never:** login, multiple users or sharing; sync or deployment; native mobile apps; backup/export (removed in S61); a JavaScript framework or build step.

| Stays as it is | Changes | Added | Must not change |
|---|---|---|---|
| Today, Upcoming, All todos, edit page, weekly review | Header nav gains a Calendar link (E05) | Month grid page (E05) | Entry model meaning, existing URLs, works without AI key |

Ambition check: with two weeks left and one person on new work, E05 is the only new epic. It is small (one read-only page over existing data), so it can be finished and tested.

## Invariants

- **INV-1 — Works without AI:** every feature has a non-AI path; no page fails when the Gemini key is missing or Gemini errors.
- **INV-2 — One AI door:** only `entries/ai.py` calls Gemini; tests never call the real API.
- **INV-3 — Local and single-user:** no login, no accounts, data stays in the local SQLite file.
- **INV-4 — The user's choice wins:** a priority or tag the user sets is never overwritten by AI (S35).
- **INV-5 — Safe requests:** pages opened with GET never change data; every change is a POST with a CSRF token; redirects only go to this site.
- **INV-6 — Escaped text:** user and AI text is never marked safe in templates.
- **INV-7 — Design tokens only:** colours live only in the `:root` token blocks of base.html; light by default, dark by switch.
- **INV-8 — Reachable by everyone:** every page works at phone width and by keyboard; buttons name their entry for screen readers; motion stops under reduced motion.

## Shared nouns and seams

| Noun | What it is | Major states | Record held in |
|---|---|---|---|
| **Entry** | A todo with optional note, due date/time, priority, repeat, pin | open → done (and back); overdue when the due date passed and open | SQLite `entries_entry` |
| **Tag** | A name grouping entries; shown as the "List" column | exists / unused | SQLite `entries_tag` |
| **Step** | A checklist item of an entry (`Subtask`) | open / done | SQLite `entries_subtask` |
| **Note** | An open, unpinned entry with note text, shown on Today | — (a view of Entry) | Entry |
| **Due label** | How a date reads: Today, Tomorrow, weekday, Overdue, Done | — | computed (`Entry.due_label`) |
| **View** | Today, Upcoming, All todos, Calendar (E05) | — | URL query (`when`, `show`) |

```mermaid
erDiagram
    ENTRY ||--o{ STEP : has
    ENTRY }o--o{ TAG : "tagged with"
    ENTRY |o--o| ENTRY : "repeats from"
```

**Seams.**

| Outside system | What crosses | Owner of the other side |
|---|---|---|
| Google Gemini (AI Studio) | Entry text out; title, date, priority, tags, summary, steps back (JSON) | Google; key in `.env` |
| Browser speech recognition | Audio to text (Chrome sends it to Google) | Browser vendor |
| GitHub Actions | Runs pytest on every push and PR | GitHub |

```mermaid
flowchart LR
    B[Browser] -- form posts --> D[Django app]
    D --> S[(SQLite)]
    D -- ai.py only --> G[Gemini]
    B -- voice --> R[Browser speech] -- text --> B
```

## Journeys

- **UJ-1 — Capture:** Prince thinks "dentist tomorrow 4pm" → types it in quick add or holds to talk on Today (E03) → an entry with date, time, priority and tags is saved (E01) → it shows under Upcoming tomorrow (E04).
- **UJ-2 — Plan the day:** Prince opens the app → Today shows due, overdue and done-today todos in time order plus recent notes (E04) → ticks them off (E01) → optionally "Plan my day" picks three (E03).
- **UJ-3 — Look ahead:** Prince wants to know when exam week is busy → Upcoming shows 7 days (E04) → **Calendar shows the whole month and moves month by month; a day opens its todos (E05)**.
- **UJ-4 — Organise and review:** Prince searches, filters by tag, selects several to mark done (E02) → on Friday, the weekly review lists done, overdue and next week, with an AI paragraph (E03).

## Epic map

### E01 — Entries and storage
Add, list, edit, delete and mark entries done; saved in SQLite and shown on start; validation. For every user; it is the handout MVP. Done: an entry survives a restart. Moves OKR-1, OKR-2. Stories: S1-S5, S8-S10, S36.

### E02 — Organise and find
Priority, tags, steps, repeat, pin, snooze, duplicate; filter, search (umlauts, tags), sort, counts, overdue mark; keep filters after actions; select several; clear done. Done: any entry is found in two clicks. Moves OKR-2, OKR-5. Stories: S11, S12, S15-S17, S20, S23, S24, S29, S31-S33, S37, S43, S50, S52 (backup, removed again in S61), S53, S61. Needs E01.

### E03 — AI assistant
One Gemini client with retry and fallback; quick add from a sentence; suggested priority and tags; summaries; steps; plan my day; weekly review; better wording; todos found in a note; voice into quick add. Done: each feature has a working non-AI path (INV-1). Moves OKR-3. Stories: S6, S7, S13, S14, S18, S19, S21, S22, S27, S30, S34, S35, S49, S51, S54, S57. Needs E01.

### E04 — Views and look (design B)
Tempo tokens and fonts, light default with dark switch, Today dashboard, Upcoming 7-day board, All todos B2 rows, band and voice wave, keyboard shortcuts, first-run help, progress line, accessibility. Done: the three views match the design and pass the phone and keyboard checks. Moves OKR-4, OKR-5. Stories: S25, S26, S28, S38-S42, S44-S48, S55, S56, S58-S60.

### E05 — Calendar month view *(next)*
A month grid of the current month, one cell per day with its open todos, done ones dimmed, overdue marked; previous/next month; a day cell links to its todos; a Calendar link in the header nav. For the primary user planning further than a week. Done: Prince sees every todo of December 2026 on one screen and can move to January. Moves OKR-4. Needs E01 (due dates) and E04 (tokens, nav).

Saved for this epic:
- "Calendar month view" — chosen by Prince on 2026-12-04 from four proposed features.
- It should match "our aesthetic" like Today and Upcoming (Prince on the Upcoming redesign).

**First epic to take up: E05**, the only one not built. Least certain: how much fits in a phone-width month (OQ-2).

## Deferred decisions and risks

| ID | Question | Settled by | Needed by |
|---|---|---|---|
| **OQ-1 — Calendar URL** | `/?when=month` like the other views, or its own `/calendar/` page | E05 story (Prince) | Before E05 starts |
| **OQ-2 — Calendar on phones** | Full grid with dots, or a list of days | E05 UX spec (Sally) | Before E05 starts |
| **OQ-3 — Feature cut-off** | Is Wed 16 Dec the last day to merge new features? | Prince with the team | 7 Dec |
| **OQ-4 — Click on a day** | Opens a day list, or opens the add form with that date | E05 story | Before E05 starts |

**Risks.**

| Risk | What is being done |
|---|---|
| Gemini free tier fails during grading | INV-1: every AI feature falls back; README says the key is optional |
| A last-minute merge breaks `main` | Protected main, CI on every PR, cut-off date (OQ-3) |
| Docs drift from the app | One read-through of `docs/` against the app before tagging v1.0.0 (OKR-5) |

```mermaid
gantt
    dateFormat YYYY-MM-DD
    title Road to submission
    BMAD docs (brief, PRD, UX, epics) :2026-12-04, 2d
    E05 calendar month view           :2026-12-06, 5d
    Feature cut-off (proposed)        :milestone, 2026-12-16, 0d
    Tag v1.0.0 and submit on Moodle   :milestone, 2026-12-18, 0d
```

## Assumptions

- OKR bands (all of OKR-1 to OKR-5) are John's proposal from the brief and repo; the team has not graded them yet.
- Epic ids E01-E05 are new in this PRD; issues and PRs so far use story ids only.
- The 16 Dec cut-off (OQ-3) comes from the brief's proposal, not a team decision.
