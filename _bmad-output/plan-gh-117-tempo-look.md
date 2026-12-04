---
title: 'S45 Tempo look: tokens, fonts, panel and header'
type: feature
ticket: ''
created: '2026-12-04'
status: built
baseline_revision: 'c360eb104f3c537c9d25db8b5802526655fc79fe'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
context:
  - '{project-root}/docs/design.md'
  - '{project-root}/docs/decisions.md'
  - '{project-root}/docs/testing.md'
  - '{project-root}/README.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Issue #117 (S45) establishes the Tempo visual foundation for later stories, but the shared Django UI still uses a narrow layout, a scattered color palette, system-only typography, and a separate list-page search.

**Approach:** Apply the approved direction B design to the shared page shell, header, search, controls, and quick add. Self-host the licensed fonts and keep this presentation-only: preserve all existing routes, view behavior, dark mode, and accessible interactions.

## Boundaries & Constraints

**Always:** Use the values and typography in `docs/design.md`; keep all CSS color literals inside token declarations; keep muted-on-panel and white-on-accent contrast at or above 4.5:1; keep phone touch targets at least 44px; retain system dark mode and all S38 accessibility features.

**Never:** Change views, URLs, database schema, or JavaScript; load fonts or styles from a CDN; implement later Round 8 stories such as the Today dashboard, redesigned todo rows, or note-editor features.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Desktop layout | Any shared page at 1280px | Centered Tempo panel, app name/nav/search in the header, no horizontal overflow | Existing page content remains available |
| Phone layout | Any shared page at 390px | Header and controls reflow, touch targets remain at least 44px, no horizontal overflow | No clipped search or navigation |
| Font loading | Static assets available or unavailable | Self-hosted Space Grotesk and Inter load without network requests; system fallback remains usable | Missing font does not break layout |
| Color contrast | Light and dark system schemes | `--muted` on `--panel` and white on `--accent` each measure at least 4.5:1 | Adjust token values if either pair fails |

</frozen-after-approval>

## Code Map

- `docs/design.md` -- source of truth for the nine design tokens, font weights, shell, header, pill controls, and quick-add dimensions; do not extend into later-story components.
- `src/entries/templates/entries/base.html` -- shared CSS, header, footer, accessibility status region, and existing scripts; apply the shell and tokens here while retaining dark mode and the shortcut/example handlers.
- `src/entries/templates/entries/list.html` -- current search form, filters, and quick-add markup; move search into the shared header and retain query parameters and example behavior without changing routes.
- `src/entries/templates/entries/edit.html`, `backup.html`, and `review.html` -- shared-shell consumers whose panels, forms, and buttons must remain usable after the global styling change.
- `src/entries/static/fonts/` -- no local font assets exist yet; add the two self-hosted font files and their OFL notices here.
- `tests/test_ux.py` and `tests/test_a11y.py` -- existing design and accessibility checks; add focused assertions for the new tokens, local fonts, header, and dimensions without weakening existing checks.
- `docs/testing.md` -- document S45 automated results, contrast/viewport checks, and screenshot evidence.

## Tasks & Acceptance

**Execution:**
- [x] `src/entries/static/fonts/` -- add variable Space Grotesk and Inter font assets plus each OFL license -- satisfy the no-CDN requirement and preserve attribution.
- [x] `src/entries/templates/entries/base.html`, `list.html` -- apply the shared Tempo shell, header navigation/search, and 52px quick-add pill -- keep current search/filter parameters and page behavior.
- [x] `src/entries/templates/entries/base.html` -- replace scattered color literals with the design tokens, apply typography and pill styling, and preserve the dark scheme -- keep every page readable and consistent.
- [x] `tests/test_ux.py`, `tests/test_a11y.py` -- cover token/font/header contracts and retain accessibility assertions -- prevent regressions in shared templates.
- [x] `docs/testing.md` -- record the full test result, measured contrast, 1280px/390px browser checks, and screenshots -- provide reviewable acceptance evidence.

**Acceptance Criteria:**
- Given any rendered page, when its styles are inspected, then the documented tokens provide the palette and raw color literals appear only in token declarations.
- Given the app loads without external network access, when pages render, then local Space Grotesk and Inter fonts are used with the documented weights and system fallback.
- Given the shared shell at 1280px, when any existing page opens, then the rounded panel, gradient page, app name, middle navigation, and right-side search match `docs/design.md` without horizontal overflow.
- Given the app at 390px, when controls are used, then the 36px desktop pills provide at least 44px touch targets and the header/search/quick-add reflow without clipping.
- Given a light or dark system preference, when text and controls render, then muted-on-panel and white-on-accent contrast each meet 4.5:1 and existing S38 accessible labels, current-page state, status announcements, and AI legend remain.
- Given a user searches, filters, quick-adds, or uses existing page actions, when the redesign is active, then existing query preservation and behavior remain unchanged; no view or URL changes are introduced.
- Given the completed change, when the full test suite and browser checks run, then all tests pass and 1280px and 390px screenshots are available in the PR.

## Implementation Notes

- Added self-hosted variable fonts with OFL notices, a shared Tempo shell/header, dynamic list navigation labels, and a single-row quick-add control; views, URLs, schema, and JavaScript remain unchanged.
- Browser measurements showed 41px form controls and smaller text links on phones, so the mobile rules now give visible interactive targets at least 44px.
- Search regression coverage verifies that `show`, `sort`, `when`, and `tag` survive header searches; contrast/font tests cover both color schemes and local assets.

## Plan Change Log

## Review Triage Log

- Quick direct review: 0 findings (0 high, 0 medium, 0 low, 0 false, 0 maybe-false). Inspected the change, context documents, instructions, tests, and screenshots against the approved intent; no actionable defects or deviations found.

## Design Notes

Use the specified design tokens as the only source for CSS color values; if semantic states need distinct presentation, express them through those tokens rather than introducing scattered literals. Keep the shared search in the header and preserve list filters/sort as hidden GET inputs on that page. Reflow the header on narrow screens instead of shrinking touch targets.

## Verification

**Commands:**
- `uv run --no-project --with-requirements requirements.txt pytest` -- passed: 417 tests.
- `uv run --no-project --with-requirements requirements.txt python src\manage.py check` -- passed: no Django system-check issues.
- `git diff --check` -- passed: no whitespace errors.

**Manual checks:**
- At 1280px and 390px, all four pages were checked in light and dark schemes. No horizontal overflow; all visible mobile interactive targets were at least 44px; local font faces loaded; quick add remained one row.
- `--muted` on `--panel`: 5.65:1 light and 8.47:1 dark. White on `--accent`: 5.40:1.
- Ten screenshots are linked in `docs/testing.md`; edit captures use the valid `/<id>/edit/` route.
