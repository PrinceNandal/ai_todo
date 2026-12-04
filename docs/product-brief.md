---
title: "Notes & Todos: product brief"
template: brief
version: 1.3.0
status: final
created: 2026-12-04
updated: 2026-12-04
author: Mary (BMAD analyst agent), for Prince Nandal
sources: [README.md, docs/backlog.md, docs/decisions.md, docs/stories.md, docs/architecture.md, docs/design.md, docs/retro.md]
---

# Notes & Todos: product brief

## Executive summary

Notes & Todos is a small, local web app (Django, SQLite) where one person keeps todos and notes in a single list and reaches them through three views: **Today** (a dashboard with today's todos, a voice panel and recent notes), **Upcoming** (a board of the next seven days) and **All todos** (the full list with search, filters, tags and bulk actions). Typing or saying a sentence such as "Dentist tomorrow 4pm" turns it into a dated todo; an optional Gemini key adds summaries, suggested priority and tags, step breakdowns, a day plan and a weekly review. Everything still works without the key.

It was built in two days by a four-person team for the Applied AI Coding course, as practice in working with an AI coding assistant and the BMAD method. The handout asks for input, list, mark as done, persistent storage and entries shown on start; the team delivered that MVP on Day 1 and has since shipped 61 stories through issues, pull requests and tests.

What matters now is the submission on **Fri 18 Dec 2026, 23:59**: the repository and its documents are the deliverable, with no presentation. The remaining work is to make the documents tell the product's story as clearly as the code does (this brief, a PRD, a UX spec and an epic map) and to add one planned feature, a **calendar month view**, so dates can be seen beyond the seven days Upcoming shows.

## Problem

- **Who:** the team members themselves as daily users, and the course grader who must judge the app and the process from the repository alone.
- **The pain for a user:** todos and quick thoughts end up in different places (notes apps, calendar, chat to self). Writing a todo "properly" (title, date, time, priority) is slow enough that people skip the date, and then the todo is forgotten.
- **The pain for the grader:** a project built quickly with AI can look like a pile of features. Without a brief, requirements and a design spec, it is hard to see why features exist and how they fit.
- **Evidence:** the handout itself names natural-language quick add as the example AI feature; the team's own use during the workshop produced the requests behind S47-S61 (dashboard, light theme, Upcoming board, B2 rows). There is no outside user research. [ASSUMPTION: the problem is felt by students like the team; not tested with anyone outside it.]

## Solution

| Part of the problem | What the app does |
|---|---|
| Thoughts and todos live in different places | One list: every entry is a todo with an optional longer note |
| Entering details is slow | Quick add parses "Dentist tomorrow 4pm" (AI, with a plain fallback); hold-to-talk voice on Today feeds the same quick add |
| Hard to see what matters now | Today dashboard: due today, overdue and done today in time order, plus recent notes |
| Hard to see the week ahead | Upcoming: one card per day for the next 7 days |
| Hard to see further ahead | **Calendar month view (next feature):** a month grid with each day's todos |
| Long notes and big tasks | AI summary, "Suggest steps" into a checklist, "Find todos in a note" |
| Losing the thread over a week | Weekly review: done, overdue and due next week, with an optional AI paragraph |

The app runs locally in the browser, is light by default with a dark switch, and works on phones.

## What makes it different

- **Against a paper list or a notes app:** dates and times are set from one typed or spoken sentence, and overdue work is shown, not hidden.
- **Against Todoist, Microsoft To Do or Apple Reminders:** those are more complete and sync across devices; this app does not try to compete there. Its difference is that it is **fully local, open and readable**: no account, no cloud, every AI call in one file with a fallback, and 500+ tests. For the course, that transparency is the point.
- **Against other student projects:** the process is part of the product: every feature traces from a backlog row to a story issue, a PR and a test row, and decisions are logged with who and why.

## Who it serves

- **Primary: a student organising their own week** (the team members are the first users). Success: they add a todo in one sentence, open Today and know what to do next.
- **Secondary: the course grader.** Success: from the README and `docs/` alone they can run the app, see why each feature exists and see the BMAD process behind it.

## Success criteria

- The app runs from the README steps on a fresh machine with Python 3.12+, with and without a Gemini key.
- All tests pass on `main` and in GitHub Actions at submission time.
- Every story in `docs/stories.md` has a closed issue and a merged PR; `docs/backlog.md` shows a final status for every row.
- Brief, PRD, UX spec and epic map exist in `docs/` and agree with the app as shipped.
- Calendar month view is merged with tests before 18 Dec, or explicitly moved out of scope in `docs/decisions.md`.
- Stop signal: if a feature is not merged with tests by **Wed 16 Dec**, it is cut rather than rushed.

## Scope

**In (version 1.0, submission):** everything already merged (S1-S61: entries, due dates, priority, tags, steps, repeat, pin, search, filters, bulk actions, Today, Upcoming, All todos, weekly review, AI features with fallback, voice on Today, dark switch), plus the calendar month view and the four BMAD documents.

**Out:** login and multiple users, sharing, sync, deployment, native mobile apps, reminders/notifications, drag-and-drop ordering, backup/export (removed in S61). These were ruled out in `docs/decisions.md` because they add effort without grading value.

## Vision

If the team keeps using it after the course, the natural next steps are reminders while the app is open, a focus timer per todo, and asking the AI questions about one's own entries ("what is due for work this week?"). None of these are planned for 1.0.

## Assumptions

- Problem section: the pain is assumed from the team's own use; no outside users were asked.
- Success criteria: the 16 Dec cut-off for new features is proposed by the analyst, not yet agreed by the team.
