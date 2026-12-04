---
title: "Notes & Todos: epics and stories"
status: final
created: 2026-12-04
updated: 2026-12-04
author: Sofia (BMAD product owner agent), for Prince Nandal
sources: [docs/prd.md, docs/ux-spec.md, docs/stories.md, docs/decisions.md]
---

# Epics and stories

The epic map from the [PRD](prd.md#epic-map), adopted as it stands, with every merged story placed under its epic and the new epic E05 sliced into stories. Story details, issues and owners stay in [stories.md](stories.md); status stays in [backlog.md](backlog.md).

**Decision (2026-12-04):** stories stay GitHub issues and rows in `stories.md`, not BMAD ticket folders, as the team decided on 2026-12-03 ([decisions.md](decisions.md)). This file is the bridge from the PRD's epics to those issues.

## Overview

| Epic | Outcome (done when) | OKRs | Stories | Status |
|---|---|---|---|---|
| **E01 — Entries and storage** | An entry survives a restart; add, edit, delete, done/undo work | OKR-1, OKR-2 | 9 | done |
| **E02 — Organise and find** | Any entry is found in two clicks | OKR-2, OKR-5 | 18 | done |
| **E03 — AI assistant** | Every AI feature has a working non-AI path | OKR-3 | 16 | done |
| **E04 — Views and look** | Today, Upcoming and All todos match design B on desktop, phone and keyboard | OKR-4, OKR-5 | 18 | done |
| **E05 — Calendar month view** | Prince sees every todo of a month on one screen and moves month by month | OKR-4 | 2 (S62, S63) | next |

```mermaid
flowchart LR
    E01[E01 Entries] --> E02[E02 Organise]
    E01 --> E03[E03 AI]
    E01 --> E04[E04 Views]
    E04 --> E05[E05 Calendar]
    E02 -. due-date add form .-> E05
```

## E01 — Entries and storage

S1 Project skeleton · S2 Entry model · S3 Add an entry · S4 List saved entries on start · S5 Mark done and undo · S8 Delete · S9 Due date and time in the form · S10 Edit · S36 Validate time without date and note length

## E02 — Organise and find

S11 Filter open/done/all · S12 Priority · S15 Search · S16 Sort · S17 Manual tags · S20 Overdue highlight · S23 Counts in filter links · S24 Clear all done · S29 Subtasks · S31 Recurring todos · S32 Pin · S33 Keep filter, search and sort after actions · S37 Search finds umlauts and tags · S43 Select several entries · S50 Snooze · S52 Backup (removed again by S61) · S53 Duplicate · S61 Remove backup; fix All todos link

## E03 — AI assistant

S6 AI client with fallback · S7 Natural-language quick add · S13 Suggested priority · S14 Summary of long notes · S18 Automatic tags · S19 Retry on Gemini error · S21 Quick add suggests priority and tags · S22 Show AI choices · S27 Plan my day · S30 AI steps · S34 Quick add shows what the AI did · S35 The user's priority wins · S49 Find todos in a note · S51 Weekly review · S54 Improve wording · S57 Voice: hold to talk

## E04 — Views and look

S25 Cleaner UI · S26 UX fixes from Sally's review · S28 Today and Upcoming views · S38 Accessible buttons and messages · S39 Clearer colours · S40 Dark mode · S41 Keyboard shortcuts · S42 First-run help · S44 Progress line · S45 Tempo look · S46 Tempo rows · S47 Today greeting · S48 Gradient band · S55 Today dashboard · S56 Recent notes · S58 Light by default · S59 Upcoming board · S60 All todos as B2

## E05 — Calendar month view

UX: [ux-spec.md, Calendar](ux-spec.md#calendar-calendar--e05-new) · Tokens: [design.md](design.md#tokens) · Invariants: [PRD](prd.md#invariants) INV-1, INV-5, INV-7, INV-8.

**Slice (Sofia's cut, no PRD story map existed):** two stories in one code lane (new view + template, then the phone layout and the add-for-a-day link, which also touches the All todos add form). S62 is the tracer: it proves the riskiest part, building a correct month grid with dates of neighbouring months.

### S62 — Calendar month grid (3 points, Prince)
Prince opens Calendar from the header and sees the current month as a grid with each day's todos, and moves to other months.

- **Given** open todos due on 4, 4 and 20 Dec 2026 and today is Fri 4 Dec, **when** Prince opens `/calendar/`, **then** a Mon-Sun grid of December shows both todos in the 4 Dec cell (time order) and one in 20 Dec, and the 4 Dec cell is marked as today.
- **Given** a cell has 5 entries, **then** 3 show and "+2 more" opens the rest in place.
- **Given** a done todo and an overdue open todo in the month, **then** the done one is crossed out and the overdue one is red with "Overdue" for screen readers.
- **When** Prince clicks "Jan ›", "‹ Nov" or "Today", **then** the grid shows that month (`?month=2027-01`); an invalid `month` shows the current month without an error.
- **When** Prince clicks a todo title, **then** its edit page opens and Save/Cancel return to the same month.
- The header nav shows Today · All todos · Upcoming · Calendar, with `[ Calendar ]` and `aria-current` on this page; a month with no todos says "Nothing due in December."
- Measure: pytest covers grid dates (a month starting on Sunday, a 6-week month, a leap February), cell order, the limit of 3, navigation and the invalid month; GET only (INV-5); no hex colours outside tokens (INV-7).

### S63 — Calendar on phones and add for a day (2 points, Prince; after S62)
On a phone the month reads as an agenda, and any day can start a new todo with its date filled in.

- **Given** a screen narrower than 36 rem, **then** the grid is replaced by one card per day that has todos or is today, in date order, ending with "No other todos this month."
- **When** Prince clicks a day number ("Add for 12 Jan"), **then** All todos opens with "Add with details" open, the due date set to 12 Jan 2027 and the title focused; saving returns to the list with the new todo.
- **Given** `?due=` is not a valid date, **then** the form opens with no due date.
- Measure: pytest covers the `due` prefill and the invalid value; browser check at 390 px and 1440 px recorded in [testing.md](testing.md); touch targets ≥ 44 px (INV-8).

**Deferred:** week numbers in the grid ([UX open question](ux-spec.md#open-questions)); ticking todos inside the grid (left out by the UX spec: the targets are too small).
