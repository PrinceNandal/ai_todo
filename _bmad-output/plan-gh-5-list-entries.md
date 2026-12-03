---
title: 'S4 List saved entries on start (#5)'
type: feature
ticket: ''
created: '2026-12-03'
status: built
baseline_revision: '52e1b136d2daf4213593c57a77d0b6561e33ef47'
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

**Problem:** Saved entries are stored but never shown, so the MVP's "list" and "shown on start" requirements (F2, F5) are not met. GitHub issue #5.

**Approach:** `entry_list` passes all entries (model default order: open first, newest first) to `list.html`, which shows title, note preview, due date/time and priority, with a friendly empty state. Keep each entry in its own `<li>` so S5 (#6) and S8 (#14) can add buttons there.

Success signal: entries added earlier appear on `/` after a server restart without any click.

</frozen-after-approval>

## Implementation Notes

Oneshot: one queryset in the view, template markup, a few CSS lines, tests.

- View passes `Entry.objects.all()` (model ordering: open first, newest first).
- Template: one `<li class="entry">` per entry (done entries struck through via CSS), note preview `truncatechars:120`, due date/time, priority label; empty-state text.
- Smoke test needed `django_db` now that `/` reads the database.
- Restart verified manually: entry created, server started twice, entry listed both times.

## Plan Change Log

## Review Triage Log

Quick review done inline against issue #5: no findings. Output is auto-escaped by Django templates; ordering comes from the model, so S5 needs no view change for it.

## Verification

**Commands:**
- `.venv/bin/pytest -q` -- expected: all pass
- add an entry, stop and restart `runserver`, `curl /` -- expected: entry still listed
