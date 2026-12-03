---
title: 'S8 Delete an entry (#14)'
type: feature
ticket: ''
created: '2026-12-03'
status: built
baseline_revision: '3954364029ed8f6f82fd624c7808adf36e0e1bde'
route: oneshot
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick-inline]
review_loop_iteration: 0
context: ['{project-root}/docs/architecture.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Entries cannot be removed, so mistakes and finished clutter stay forever (F8). GitHub issue #14.

**Approach:** A POST-only `entry_delete` view at `/<id>/delete/` (architecture.md section 4) that deletes the entry and redirects to `/`; a small Delete form button inside each entry's `<li>` with a browser confirm. GET changes nothing.

Success signal: clicking Delete and confirming removes exactly that entry from the list.

</frozen-after-approval>

## Implementation Notes

Oneshot: one view, one URL, one form button, tests.

- `entry_delete` with `require_POST` (GET gets 405) and `get_object_or_404`; button is a CSRF form with an inline `confirm()`.

## Plan Change Log

## Review Triage Log

Quick review done inline against issue #14: no findings.

## Verification

**Commands:**
- `.venv/bin/pytest -q` -- expected: all pass
