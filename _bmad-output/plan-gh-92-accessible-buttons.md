---
title: 'S38 Accessible buttons, announced messages, visible AI meaning (#92)'
type: feature
ticket: ''
created: '2026-12-04'
status: built
baseline_revision: 'e487675c2b2203aa2142ad7aa14478cf23f34c5c'
route: oneshot
route_source: auto
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context: []
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Done/Edit/Delete repeat on every card, so a screen reader hears "Done, Done, Done" without knowing which entry. The filter and sort navs have no label and the active link is shown by colour only. Flash messages are not announced; add, edit, done/undone and delete give no feedback; Clear done says "Deleted 1 done entries." The meaning of "AI suggested" is only in a `title` tooltip that touch and screen-reader users never get.

**Approach:** Hidden entry titles in the card buttons, `aria-label` on the navs and `aria-current="page"` on the active link, `role="status"` on the messages list, short success messages with correct plurals, and visible text explaining the AI mark (a legend line under the list when a mark is shown, and a note on the edit page). Success signal: each card button's accessible text names its entry, and every action shows an announced message.

</frozen-after-approval>

## Implementation Notes

Oneshot: about 90 lines across list.html, edit.html, base.html, views.py and one new test file.

- Quick add messages are left to S34 (#88), which adds the "what the AI did" success message; S38 does not touch quick add.
- S33 (#87) also changes list.html links and redirects; whoever merges second resolves list.html.
- Stacked on S35 (#100) because both change views.py.

## Verification

**Commands:**
- `.venv/bin/python -m pytest -q` -- expected: all tests pass

## Review Triage Log

Quick review (1 pass): 6 findings; 5 patched, 1 deferred.
- medium, patch: `busy()` saved `textContent`, so after Back the Summarize button showed its hidden title as visible text. Now saves and restores `innerHTML`.
- low, patch: `role="status"` on the `<ul>` removed its list role. Moved to a wrapping `<div>`.
- low, defer: messages arrive with a full page load, so some screen readers may not speak them. Reliable announcing needs a region that exists before the text is added (JS); logged in deferred-work.md.
- low, patch: a successful Summarize gave no message. Now says `Summarized "<title>".`
- low, patch: the legend showed for an `ai_tags` entry with no tags left (no mark on screen). `has_ai_marks` now matches the template; test added.
- low, patch: two links had `aria-current="page"`. Now `aria-current="true"` (current item in a set).
- low, patch: legend said "this value" though the mark also sits next to tags. Reworded.
