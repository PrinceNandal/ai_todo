# Design: the "Tempo" look

Source: the shared Claude design canvas "Cool UI Ideas", direction **B** (screens B, B2 and B3: Today dashboard, All todos, Notes editor), chosen by the team on 2026-12-04.
Round 8 stories (S45-S49) build it. This file is the reference: when a story says "as in design.md", these are the values.

**Not taken from the design:** login (B1) and team page (B4). The backlog keeps accounts and sharing out of scope. **Voice was taken on 2026-12-04** (S57): "Hold to talk" on the Today dashboard; "Talk" and "Dictate" on other screens are still not built. The design's "Notes" page becomes the edit page of an entry with a long note. The app has no separate notes.

## Tokens

All colours become CSS variables in `base.html` (S45). Later stories use the variables, never raw hex values, so dark mode (S40) only has to override variables. Since S58 light is the default and dark is a header switch (`:root[data-theme="dark"]`).

| Token | Value | Used for |
|---|---|---|
| `--page` | radial gradient `#DADADD` to `#BFBFC4` | page background behind the panel |
| `--panel` | `#CFCFD3` | the main rounded panel |
| `--field` | `#DDDDE1` | inputs, note cards, editor area |
| `--line` | `#A9A9AF` | row dividers, header underline |
| `--ink` | `#1A1A1F` | text, active pill background, check dot border |
| `--muted` | `#4A4A52` | small labels, due dates |
| `--done-text` | `#52525A` (darkened in S46: `#6A6A72` is only 3.4:1 on `--panel`) | crossed-out done titles |
| `--accent` | `#A0479E` (purple) | primary button, ticked check dot, AI mark |
| `--danger` | keep the current red | overdue only (S39 rule) |

Panel: `border-radius: 22px`, `border: 1px solid rgba(255,255,255,.6)`, shadow `0 40px 80px -30px rgba(120,60,180,.45)`, max width 1360 px, padding `20px 32px 28px`.

## Type

- Headings: **Space Grotesk** 500, UPPERCASE, `clamp(30px, 3.6vw, 46px)`, line-height 1.02.
- App name: the design says "TEMPO"; the app keeps its own name **Notes & Todos**, set in Space Grotesk 700, 22 px.
- Body: **Inter** 400/500/600, 14 px.
- Small labels (column headers, counts, due dates): 10-11 px, 600, UPPERCASE, `letter-spacing: .08em-.1em`.
- Fonts are self-hosted in `src/entries/static/fonts/` (both are SIL Open Font License). No Google Fonts link: the team decided against CDNs (decisions.md, S25). Fallback `system-ui`.

## Components

- **Pill buttons and filters:** height 36 px, `border-radius: 18px`, 11 px uppercase, `1px solid var(--ink)`. The active pill is filled `--ink` with white text. The primary button is filled `--accent`.
- **Quick add:** one pill field, 52 px high, `--field` background, a "+" on the left and "Enter ↵" hint on the right; placeholder "Add a todo… e.g. Dentist tomorrow 4pm".
- **Todo rows (All todos):** grid `28px | task | tags | due`. Rows are at least 52 px with a 1 px `--line` divider and a header row in small labels: "Task · Tags · Due". The round **check dot** (16 px circle, `1.5px` border) is the Done/Undo button: filled `--accent` when done, title crossed out in `--done-text`.
- **Header:** app name left, nav in the middle (uppercase 11 px; current page in brackets `[ All todos ]` and bold), search pill right.
- **Page title block:** small label above ("4 open · 7 done"), big uppercase heading below; filter pills on the right.
- **Today greeting:** "Fri · 4 Dec · 2 of 5 done" label and the heading "Good afternoon. Three things left today."
- **Gradient band:** a row of 60 thin slabs with purple-to-orange gradients slowly turning (`rotateX`), 90 px high, purely decorative (`aria-hidden`). It must stop under `prefers-reduced-motion: reduce`.
- **Note editor card:** `--field` background, `border-radius: 18px`, the note in 15 px with line-height 1.7, and at the bottom a strip "Found 2 todos in this note. [Add them]".

## Accessibility checks for every Round 8 story

- Text contrast at least 4.5:1. `--muted` on `--panel` and white on `--accent` must be checked; darken if they fail.
- Keep everything S38 added: hidden entry titles in buttons, `aria-current`, `role="status"`, the AI legend.
- Touch targets stay at least 44 px (S26). The 36 px pills need 44 px of clickable height on phones.

## Today dashboard (Round 9, S55-S57)

The Today view is screen B: greeting left, "+ New note" pill right (52 px, `--ink` border), then three equal columns with 40 px gaps.

- **Todos:** label "TODOS", rows of at least 64 px with a 22 px check dot, the title (17 px) and the time on the right (12 px uppercase, `--muted`): the due time, else "Done", "Overdue" or "—".
- **Voice panel:** `--voice-bg` (#C3C3C8 light, #1C1C21 dark), radius 28 px, at least 620 px high. Status "● READY" / "● LISTENING" (dot turns `--accent`), a 36-slab wave as in the design file: each slab shaded from `hsl(hue 65% 74%)` at the top to `hsl(hue 60% 42%)` at the bottom, the hue running from pink 330 (`--wave-hue-start`) to light blue 200 (`--wave-hue-end`) left to right, 3 px rounded slabs overlapping by 1 px, the spoken sentence as a 22 px quote, and the purple "HOLD TO TALK" pill with a mic icon. The wave turns a full circle every 5 s (1.5 s while listening) and stands still under reduced motion. On Today the S48 band under the header is not shown: the wave is in this panel.
- **Recent notes:** `--field` cards, radius 18 px: small label ("MEETING · 10:30"), title in Space Grotesk 22 px, note cut to two lines. The pinned card is `--ink` with `--panel` text.
- Below 900 px the columns stack: todos, notes, voice.

