---
title: 'Assigned UI backlog #93, #105, #106, #107'
type: feature
ticket: ''
created: '2026-12-04'
status: built
baseline_revision: 'de5430150031d2c15f0216e0e21c60e9c352c52a'
route: full
route_source: auto
risk: medium
review: quick
review_source: pinned
lenses_ran: []
review_loop_iteration: 0
context: ['{project-root}/README.md', '{project-root}/docs/decisions.md', '{project-root}/docs/testing.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** The list has several confusing visual details, first-time users get no quick-add examples, keyboard users lack shortcuts, and bright pages do not follow the system dark-mode preference.

**Approach:** Implement all four assigned issues (#93, #105, #106, #107) in the server-rendered Django UI, preserving existing add, filter, search, and delete behavior.

## Boundaries & Constraints

**Always:** Follow the issue acceptance criteria; keep templates and inline JavaScript consistent with the existing no-framework approach; use system preference for dark mode; verify responsive rendering, contrast, keyboard behavior, and existing tests.

**Never:** Add database changes, a theme toggle, external CSS/JavaScript dependencies, or bypass the repository's branch-and-PR workflow for protected `main`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| First visit | No entries, no search/filter | Show three example buttons; selecting one fills and focuses quick add without submitting | No request until user submits |
| Empty filtered results | No matching entries, active search/tag/open/done filter | Show the existing empty result message without examples | No false first-run prompt |
| Any saved entry | At least one entry globally | Never show first-run examples, even when current filter has no matches | Existing empty-result behavior remains |
| Keyboard shortcuts | Focus outside editable fields | `n` focuses quick add; `/` focuses search; Escape blurs an editable field | Shortcuts do not intercept typing or modifier combinations |
| Theme preference | Browser light or dark preference | All UI surfaces and text use matching readable colors; no app toggle | No JavaScript required for theme |

</frozen-after-approval>

## Code Map

- `src/entries/templates/entries/base.html` -- shared CSS, colors, focus styles, and existing busy-button JavaScript; keep new behavior inline and dependency-free.
- `src/entries/templates/entries/list.html` -- quick-add field, search/filter toolbar, empty state, priority badges, and per-entry delete confirmation.
- `src/entries/views.py` -- `entry_list` derives filters and global counts; add a server-side first-run eligibility flag based on all entries and active filters.
- `src/entries/forms.py` -- `EntryForm.__init__` controls the label suffix used by both add and edit forms.
- `tests/test_views.py`, `tests/test_clear_done.py`, `tests/test_ux.py` -- existing list, empty state, clear-done, and shared UX expectations; extend focused behavior coverage here.
- `docs/decisions.md`, `docs/testing.md` -- record system-following dark-mode choice and acceptance evidence without claiming unrun browser checks.

## Tasks & Acceptance

**Execution:**
- [x] `src/entries/views.py`, `src/entries/templates/entries/list.html` -- gate first-run examples on an empty global list with no active search/filter, and make example buttons fill but not submit quick add.
- [x] `src/entries/forms.py`, `src/entries/templates/entries/list.html` -- remove label colons, fit the 375px placeholder, distinguish overdue/high priority, separate Clear done, and name the entry in delete confirmation.
- [x] `src/entries/templates/entries/base.html`, `src/entries/templates/entries/list.html` -- use accessible CSS color tokens for system dark mode and add non-interfering `n`, `/`, and Escape shortcuts with a visible hint.
- [x] `tests/test_views.py`, `tests/test_clear_done.py`, `tests/test_ux.py` -- cover empty/global/filter gating, examples, badge and confirm output, label/placeholder output, and shortcuts/hint.
- [x] `docs/decisions.md`, `docs/testing.md` -- document the system preference choice and verified issue results.

**Acceptance Criteria:**
- Given a fresh list, when no search or filter is active, then three example sentences appear as buttons and selecting one only fills quick add.
- Given any saved entry or an active search/filter, then the examples are absent.
- Given list cards, then only overdue entries have the red left border; High has a distinct `! High` chip, Medium has no chip, Clear done is not a sort pill, and delete confirmation names the title.
- Given add/edit forms at 375px, then the quick-add placeholder fits and field labels have no trailing colon.
- Given a dark system preference, then all surfaces, controls, badges, messages, overdue styling, and focus indicators remain readable at 4.5:1 text contrast; light mode remains readable, with no theme toggle or theme JavaScript.
- Given a user outside an editable field, when `n` or `/` is pressed, then quick add or search receives focus; typing in a field is unaffected and Escape blurs the focused field.
- Given desktop and 375px browser widths in both color schemes, then the app has no horizontal overflow and all four issue behaviors work; the complete existing test suite passes.

## Implementation Notes

- Implemented all four issues without model or migration changes.
- Browser checks at 1280px and 375px in both schemes found no overflow; measured minimum text contrast was 4.67:1 light and 4.83:1 dark. Verified shortcut behavior, example fill-without-submit, priority borders/chips, Clear done styling, and title-specific confirmation.
- `uv run --no-project --with-requirements requirements.txt pytest` passed all 226 tests.
## Plan Change Log

## Review Triage Log

- **low / patch** — Shift+N was lowercased to `n` and the handler omitted `shiftKey` from its modifier guard, so it triggered quick add despite the no-modifier-combinations acceptance criterion. Added `event.shiftKey` to the guard.

## Design Notes

Reuse shared color variables rather than adding a theme framework. Keep keyboard behavior in the existing inline-script style, separate from theme styling. Examples are rendered only from server-derived state; the client-side handler only fills the input. Preserve the existing clear-done POST flow and safely render the entry title in its confirmation message.

## Verification

**Commands:**
- `uv run --no-project --with-requirements requirements.txt pytest` -- expected: all existing and added tests pass.

**Manual checks:**
- Run the app and check light/dark appearance at desktop and 375px; verify 4.5:1 text contrast and no horizontal overflow.
- Exercise keyboard shortcuts, example-button fill without submit, title-specific delete confirmation, and filtered-empty behavior in the browser.
