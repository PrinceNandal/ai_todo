---
title: "Notes & Todos: UX spec"
template: ux-system
version: 1.0.0
status: final
created: 2026-12-04
updated: 2026-12-04
author: Sally (BMAD UX designer agent), for Prince Nandal
sources: [docs/prd.md, docs/design.md, src/entries/templates/entries/base.html, today.html, upcoming.html, list.html, edit.html, review.html]
---

# Notes & Todos: UX spec

## Table of Contents

- [Design brief and foundation](#design-brief-and-foundation)
- [Visual identity and tokens](#visual-identity-and-tokens)
- [Information architecture](#information-architecture): nav, routes, breakpoints
- [Screens](#screens): Today, Upcoming, All todos, Calendar (new), edit, weekly review
- [Component and state patterns](#component-and-state-patterns): empty, busy, error, AI fallback
- [Interaction and accessibility](#interaction-and-accessibility): keyboard, screen readers, motion, microcopy
- [Key system flows](#key-system-flows): UJ-1 to UJ-4
- [Artifacts and handoffs](#artifacts-and-handoffs)
- [Open questions](#open-questions)

## Design brief and foundation

- **Product:** a local, single-user web app; see the [PRD](prd.md) for journeys (UJ-1 to UJ-4) and invariants (INV-1 to INV-8).
- **Form factor:** desktop browser first (1360 px panel), fully usable on phones down to 360 px.
- **Design system posture:** organic growth on one inherited direction, the "Tempo" look (design B of the team's "Cool UI Ideas" canvas). No component library, no JavaScript framework.
- **Contracts:** [design.md](design.md) is the visual contract (tokens, type, components; the DESIGN.md role). This file is the experience contract (navigation, screens, states, flows; the EXPERIENCE.md role). On conflict, design.md wins for values and this file for behaviour. The code in `base.html` must match both.

## Visual identity and tokens

All values live in [design.md](design.md#tokens) and only in the `:root` / `:root[data-theme="dark"]` blocks of `base.html` (INV-7; a test fails on any other hex colour).

| Role | Token | Light |
|---|---|---|
| Page, panel, field | `--page`, `--panel`, `--field` | greys `#DADADD`-`#BFBFC4`, `#CFCFD3`, `#DDDDE1` |
| Text | `--ink`, `--muted`, `--done-text` | `#1A1A1F`, `#4A4A52`, `#52525A` |
| Action and AI | `--accent` | purple `#A0479E` |
| Overdue only | `--danger` | red |
| Decoration | `--band-hue-*`, `--wave-hue-*`, `--voice-bg` | pink→orange band, pink→blue wave |

- **Type:** Space Grotesk 500 uppercase headings, Inter 14 px body, 10-11 px uppercase labels. Self-hosted.
- **Shape:** panel radius 22 px; cards 18 px; pills 18 px (36 px high, 52 px for quick add and "+ New").
- **Theme:** light by default; the header "Dark" button switches and is remembered in the browser.
- **Contrast:** `--muted` on `--panel` and white on `--accent` are ≥ 4.5:1 in both themes (tested).

## Information architecture

```mermaid
flowchart LR
    H[Header: Notes & Todos · nav · search · Dark] --> T[Today<br/>/?when=today]
    H --> A[All todos<br/>/?show=all]
    H --> U[Upcoming<br/>/?when=upcoming]
    H --> C[Calendar<br/>/calendar/ NEW]
    T & A & U & C -- title --> E[Edit entry<br/>/id/edit/]
    H --> R[Weekly review<br/>/review/]
    F[Footer] --> R
```

- **Header nav order:** Today · All todos · Upcoming · Calendar · Review, then the Dark/Light switch. The current page shows in brackets and bold (`[ Today ]`) with `aria-current="page"`. Nav links never carry the current filter (fixed in S61).
- **Search** is in the header on every page; a search or tag on Today, Upcoming or Calendar shows the All todos list with results.
- **Footer:** a second link to Weekly review.
- **Modals:** none. Forms open inline (`<details>`), confirmations use the browser's confirm dialog.
- **Breakpoints:** 900 px (Today columns stack: todos, notes, voice); 36 rem ≈ 576 px (phone: rows on two lines, band hidden, 44 px touch targets, calendar becomes an agenda).

## Screens

### Today (`/?when=today`) — S55-S57
Greeting label ("Fri · 4 Dec · 2 of 5 done") and heading ("Good afternoon. Two things left today."), "+ New note" pill. Three columns: **Todos** (due today, done today and overdue, in time order; check dot, title, time or "Done"/"Overdue"/"—"), **Voice** (status, turning wave, last sentence, "Hold to talk"), **Recent notes** (two newest note cards plus the pinned card). No list tools on this page.

### Upcoming (`/?when=upcoming`) — S59
Label "Sat 5 Dec – Fri 11 Dec · N open", heading, "+ New todo". Seven day cards ("Tomorrow · 5 Dec", then weekdays), each with its count and rows (check dot, title, time). An empty day says "Free" and is dimmed.

### All todos (`/?show=all`) — S60
Title block with counts and filter pills (open / done / all, Today, Upcoming, tags, sort). Quick add pill, "Add with details" panel. One-line rows: check dot · Task · List (tags) · Due · "⋯" menu (Pin, Edit, Suggest steps, Summarize, Delete). Select boxes appear on hover or focus and always on phones; the bulk bar appears once one is ticked. Overdue rows get a red inset line and a red due label.

### Calendar (`/calendar/`) — E05, new
Settles PRD OQ-2 and OQ-4.

- **Title block:** label "December 2026 · N open", heading "December." and the pills "‹ Nov", "Today", "Jan ›". The month comes from `?month=2026-12`; a bad or missing value shows the current month.
- **Grid (desktop and tablet):** seven columns Mon-Sun with small-label headers; 5 or 6 week rows. Each cell is a `--field` card (radius 14 px) with the day number top left. Days of the neighbouring months are shown dimmed and empty. Today's cell has a 2 px `--ink` border and its number in a filled `--ink` circle.
- **Cell content:** that day's entries, time order, all-day ones last: a 8 px dot (`--accent` filled when done) and the title, one line, cut with an ellipsis; the time in `--muted` before the title when set. Done entries are crossed out in `--done-text`. Open entries due before today are red (`--danger`) in their cell, as in All todos. At most **3** per cell, then "+2 more", which expands the cell in place (a `<details>`), so no entry is ever hidden for good.
- **Click on a day (OQ-4):** a title opens that entry's edit page and comes back to the same month (`?next=`). The day number is a link "Add for 4 Dec", which opens All todos with "Add with details" open, the due date filled with that day and the title focused (`?new=todo&due=2026-12-04#add-details`). Ticking is not offered in the grid: the dots are too small for a reliable 44 px target.
- **Phone, below 36 rem (OQ-2):** the grid becomes an **agenda**: one card per day that has entries or is today, in date order, styled like the Upcoming day cards ("Fri · 4 Dec", count, rows with check dot and time). Days without entries are left out, with one line "No other todos this month." at the end. The month pills stay at the top.
- **Empty month:** the grid still shows; one line under the title: "Nothing due in December."
- **Decoration:** the header band shows as on All todos; no new animation.

### Edit entry (`/<id>/edit/`)
Form (title, note, due date and time, priority, tags, repeat, pinned), Save / Cancel back to where the user came from, "Improve wording" (AI suggestion with "Use it" / "Keep mine"), Duplicate, "Move the due date" (Tomorrow, Next week), "Todos in this note" for long notes, and the checklist of steps.

### Weekly review (`/review/`)
"Write my review" (AI paragraph, busy text "Writing…"), then three lists: Done this week, Still open and overdue, Due next week, each with its count. Works fully without AI.

## Component and state patterns

| State | Rule | Where it shows |
|---|---|---|
| **Empty** | One plain sentence saying what is missing and nothing else: "Nothing due today.", "Nothing due in the next 7 days.", "No notes yet.", "Free", "Nothing due in December." The first-run list shows three example quick adds. | every view |
| **Busy** | The submit button is disabled and says what is happening ("Adding…", "Summarizing…", "Thinking…", "Writing…") so a slow AI call is not sent twice. | every AI form |
| **AI fallback** | No key or a Gemini error never shows an error page; the plain result is saved and the message says what happened ("summary not available"). | INV-1 |
| **Success / error message** | One line under the header with `role="status"`; errors in `--danger-bg`. | after every POST |
| **Form error** | Message next to the field; the typed values stay. | add, edit |
| **Overdue** | Red due label and inset line; the word "Overdue" for screen readers, never colour alone. | rows, calendar |
| **Done** | Filled `--accent` dot, title crossed out in `--done-text`. | everywhere |
| **Voice unsupported / blocked** | "Voice needs Chrome, Edge or Safari. Type in All todos instead." / "Microphone blocked"; the button stays off. | Today |

## Interaction and accessibility

- **Keyboard:** `n` focuses quick add, `/` focuses search; everything reachable by Tab with a visible focus ring; the row "⋯" menu is a `<details>`, so Enter and Space open it.
- **Screen readers:** each button names its entry ("Done: Pay rent", "Actions: Pay rent"); due labels have a full hidden date ("Due Fri 4 Dec 2026 at 16:00, overdue"); decoration (band, wave, slabs) is `aria-hidden`. The calendar grid is a `<table>` with column headers, each day cell a header for its entries, and the phone agenda a list of sections with `h2` day labels.
- **Touch:** 44 px minimum targets on phones.
- **Motion:** the band and the voice wave stop under `prefers-reduced-motion: reduce`.
- **Microcopy voice:** short, plain, sentence case in messages ("Added “Pay rent”."), uppercase only for small labels and pills; say what happened, never blame the user; numbers as words in headings ("Two things left today").
- **Banned:** colour as the only signal, hover-only actions on touch screens, auto-playing sound, pop-up modals.

## Key system flows

**UJ-1 — Capture (Prince, on Today).** 1. Holds "Hold to talk" and says "Dentist tomorrow at four". 2. Status turns "● LISTENING", the wave speeds up. 3. On release the sentence shows as the quote and is posted to quick add. 4. *Climax:* the message "Added “Dentist”, due tomorrow at 16:00" appears and it shows in Upcoming tomorrow. *Failure:* no AI key → saved with the sentence as the title; voice unsupported → note shown, user types in All todos.

**UJ-2 — Plan the day (Prince, on Today).** 1. Opens the app: Today lists due, overdue and done-today in time order. 2. Ticks a dot: the row crosses out and the count in the heading drops. 3. *Climax:* "Nothing due today." when all are done.

**UJ-3 — Look ahead (Prince, Upcoming → Calendar).** 1. Upcoming shows the next 7 days. 2. Clicks **Calendar**: December's grid shows every due todo. 3. Clicks "Jan ›" to see exam week. 4. Clicks the day number of 12 Jan: All todos opens with the add form, due date 12 Jan, title focused. 5. *Climax:* saves, returns to Calendar, the todo is in the 12 Jan cell. *Failure:* invalid `?month=` → current month, no error.

**UJ-4 — Organise and review (Prince, All todos → Weekly review).** 1. Filters by a tag, ticks three boxes, "Mark done" in the bulk bar. 2. On Friday opens Weekly review from the footer. 3. *Climax:* "Write my review" adds a short paragraph; without AI the three lists still show.

## Artifacts and handoffs

- Design source: the shared Claude artifact "Cool UI Ideas" (screens B, B2), linked in [design.md](design.md).
- Mockups for the calendar are not drawn separately: it reuses the Upcoming day card and the All todos title block, so the first build is the mockup and is checked in the browser at 1440 px and 390 px (recorded in [testing.md](testing.md)).

## Open questions

| Question | Owner | Revisit when |
|---|---|---|
| Calendar URL: `/calendar/` (proposed here, own view) or `/?when=month` (PRD OQ-1) | Prince, in the E05 story | Before the story starts |
| Should week numbers show in the calendar (useful for exam weeks)? | Prince | After the first browser check |
