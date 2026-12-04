---
title: 'D9 Ship one-call quick add and update the docs (#94)'
type: feature
ticket: ''
created: '2026-12-04'
status: built
baseline_revision: 'de5430150031d2c15f0216e0e21c60e9c352c52a'
route: oneshot
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: ['{project-root}/docs/architecture.md']
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Quick add made three Gemini calls one after another (parse, priority, tags), up to 30 s, and gemini-2.5-flash "thinks" before answering. The faster version (one call returning title, date, time, priority and tags; thinking off) is built but uncommitted, and the docs still describe the old contract. Turning thinking off with `thinking_budget=0` also makes gemini 3.x models reject every request (400 INVALID_ARGUMENT, checked live on 2026-12-04), so switching `GEMINI_MODEL` would break all AI features.

**Approach:** Ship the one-call change; send `thinking_budget=0` only for gemini-2.5 models; update architecture.md, testing.md and decisions.md. Success signal: a live quick add with gemini-2.5-flash returns all five fields in one request, and a 3.x model no longer gets a 400 for the thinking setting.

</frozen-after-approval>

## Implementation Notes

Oneshot: about 40 lines beyond the already-written ai.py/views.py change, mostly docs.

- `src/entries/ai.py` -- `_call_gemini` adds `thinking_config` only when the model name starts with `gemini-2.5`.
- `tests/test_ai.py` -- test that a 3.x model gets no thinking config.
- `docs/architecture.md` -- diagram and quick-add contract show priority and tags from the same call.
- `docs/testing.md` -- limitation line: quick add is one call (up to 10 s).
- `docs/decisions.md` -- one decision line (plus a line recording Joshua joining and taking S39/D10).
- Live check 2026-12-04: gemini-2.5-flash and gemini-3.5-flash-lite both returned all five fields in one call (2-9 s); no 400 on 3.x.
- Surprise: gemini-2.5-flash-lite and gemini-2.0-flash are retired for new users (404).

## Verification

**Commands:**
- `.venv/bin/python -m pytest -q` -- expected: all tests pass

## Review Triage Log

Quick review (1 pass): 5 findings patched, 1 not applicable.
- medium, patch: `_no_thinking` matched all gemini-2.5 models, but gemini-2.5-pro rejects a budget of 0. Now matches gemini-2.5-flash only; docs and decisions.md say the same; test covers 2.5-pro.
- low, patch: `models/gemini-2.5-flash` missed the prefix check, so thinking stayed on silently. Prefix stripped; test added.
- low, patch: `test_one_call_gives_priority_and_tags` did not check tags. Now it does.
- low, patch: the removed "saved as before" case (parse OK, no priority and no tags) had no replacement. New test for both None and missing keys.
- low, patch: architecture.md still named `summarize(note)` and left out `suggest_tags`. Contract lines fixed.
- false: "no AGENTS.md/CLAUDE.md": true but not a defect; the repo has none.
