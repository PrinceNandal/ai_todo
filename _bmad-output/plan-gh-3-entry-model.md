---
title: 'S2 Entry model stored in SQLite (#3)'
type: feature
ticket: ''
created: '2026-12-03'
status: built
baseline_revision: 'c1568a45c2e398553d87b9a619c9cc57de3f8809'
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

**Problem:** Entries cannot be stored yet; S3-S5 (#4-#6) all need the Entry table. GitHub issue #3.

**Approach:** Add the `Entry` model to `src/entries/models.py` with exactly the fields in docs/architecture.md section 4, a migration, admin registration, and model tests. Default order: open first, then newest. No views or forms (S3/S4).

Success signal: `migrate` applies on an empty database, entries can be created in /admin/, and `pytest` shows a saved entry read back unchanged.

</frozen-after-approval>

## Implementation Notes

Oneshot: one model, one admin class, one generated migration, a few tests.

- `Entry` with `Priority` TextChoices; fields exactly per architecture.md section 4; `__str__` returns the title.
- Admin: list, filter by done/priority, search title/note.
- Migration `entries/0001_initial.py` regenerated on a fresh database after the ordering fix.

## Plan Change Log

## Review Triage Log

Quick review done inline by the build agent against issue #3: 2 findings, both patched.
- medium, patched: ordering by `-created_at` alone left ties undefined, so the ordering test could fail when two rows share a timestamp; added `-id` as tie-breaker.
- medium, patched: the "seen in the Django admin" criterion had no test; added an admin changelist/add-page test.

## Verification

**Commands:**
- `cd src && ../.venv/bin/python manage.py makemigrations --check --dry-run` -- expected: no changes (migration committed)
- `cd src && ../.venv/bin/python manage.py migrate` -- expected: entries.0001_initial applies
- `.venv/bin/pytest -q` -- expected: all pass
