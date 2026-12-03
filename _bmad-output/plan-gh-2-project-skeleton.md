---
title: 'S1 Project skeleton runs locally (#2)'
type: chore
ticket: ''
created: '2026-12-03'
status: built
baseline_revision: '4bae737f77bb2edee92ef68c164e687ae3c7d448'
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

**Problem:** The repo has no application yet, so nobody can run or test anything; every MVP story (S2-S5, issues #3-#6) needs a working Django project to build on. GitHub issue #2.

**Approach:** Create the Django 6.1 project in `src/` per docs/architecture.md sections 3 and 5: `config/` settings reading `.env` with safe local defaults (TIME_ZONE Europe/Berlin, USE_TZ), an empty `entries` app with a placeholder home page at `/` (url name `entry_list`), pinned `requirements.txt`, `.env.example`, `pytest.ini` at the root with one smoke test, and a README "How to run" section. No Entry model (that is S2, #3).

Success signal: on a fresh clone the README steps end with a page at http://127.0.0.1:8000 and `pytest` passes.

</frozen-after-approval>

## Implementation Notes

Oneshot: mostly framework-generated boilerplate plus ~100 hand-written lines across small files.

- Generated with `django-admin startproject config .` and `startapp entries` in `src/`; removed `entries/tests.py` (tests live in `tests/`) and the `.gitkeep` files.
- Settings: `.env` loaded from the repo root; secret key, debug from env with local defaults; `ALLOWED_HOSTS` localhost; `entries` installed; `Europe/Berlin`.
- Home page `entry_list` renders a placeholder `list.html` extending `base.html`.
- README gained a "How to run the app" section and the team names.
- Surprise: port 8765 was taken by another local program; verified on port 8799 instead. Default runserver port 8000 is unaffected.

## Plan Change Log

## Review Triage Log

Quick review done inline by the build agent (no review subagent), against issue #2's criteria: 1 finding.
- medium, patched: `DJANGO_DEBUG=true` (lower case) turned debug off silently; now compared case-insensitively.

## Verification

**Commands:**
- `cd src && ../.venv/bin/python manage.py check` -- expected: no issues
- `cd src && ../.venv/bin/python manage.py migrate` -- expected: applies built-in migrations
- `.venv/bin/pytest` -- expected: smoke test passes
- start `runserver`, `curl` http://127.0.0.1:8000/ -- expected: HTTP 200 with the page title
