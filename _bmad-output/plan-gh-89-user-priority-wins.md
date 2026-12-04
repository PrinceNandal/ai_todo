---
title: 'S35 The user''s priority always wins; one AI call on the add form (#89)'
type: bugfix
ticket: ''
created: '2026-12-04'
status: built
baseline_revision: 'c42badb1e939c90ddd2794dff86b3bec6ebaf235'
route: full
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

**Problem:** On the "Add with details" form, choosing Medium on purpose is treated like "let the AI decide" (views.py:21), so the AI can overrule the user's choice. The form also asks Gemini twice in a row (priority, then tags), up to about 20 s when Gemini is busy.

**Approach:** The add form gets a first priority option "Let AI choose" (blank, preselected); only a blank priority goes to the AI. Priority and tags come from one Gemini call, built like D9's quick-add call. Success signal: picking Medium saves Medium without any AI call, and an entry with blank priority and no tags makes exactly one Gemini call.

## Boundaries & Constraints

**Always:** Low, Medium or High chosen by the user is saved as chosen and never sent to the AI. Typed tags always win (as today). Each part (priority, tags) falls back on its own: blank priority with no AI answer saves Medium; no AI tags saves no tags. AI marks (`ai_priority`, `ai_tags`) set only for values the AI actually filled. No AI call when the form is invalid, or when the user gave both priority and tags.

**Never:** No "Let AI choose" on the edit page (it shows the entry's current priority, as today). No change to quick add (D9) or summary. No model or migration change. No async or background work. Not S33 (#87, keeping filters on redirect) or S38 (#92, button labels).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| User picks Medium | priority=medium, tags="" | Saved Medium, ai_priority False; one call for tags only | No error expected |
| Blank priority and tags | priority="" or missing, tags="" | One call; AI priority and tags saved with marks | AI None: Medium, no tags, no marks |
| Blank priority, typed tags | priority="", tags="home" | One call; only priority used; tags stay "home" | AI None: Medium |
| Chosen priority, typed tags | priority=low, tags="home" | No AI call | No error expected |
| Edit page | any POST | Priority as chosen, no AI call (as today) | No error expected |
| Invalid form | title="" | No AI call, form errors shown | No error expected |

</frozen-after-approval>

## Code Map

- `src/entries/forms.py` -- `EntryForm.__init__` and `clean_priority`: for a new entry (no `instance.pk`), prepend `('', 'Let AI choose')` to the priority choices and make it the initial value; `clean_priority` stays (blank returns `instance.priority`, Medium for a new entry), and records `self.ai_chooses_priority = True` when blank on a new entry. Edit form unchanged.
- `src/entries/ai.py` -- add `suggest_details(title, note) -> {'priority', 'tags'} | None` with one prompt (reuse wording of PRIORITY_PROMPT and TAGS_PROMPT, JSON-as-data line), parsed with `_optional(_clean_priority, ...)` and `_optional(_clean_tags, ...)`. Remove `suggest_priority`, `suggest_tags` and their prompts: after this change nothing calls them (D9 removed quick add's use). Keep `summarize_note`, `parse_quick_add`, the helpers.
- `src/entries/views.py` -- `entry_list` POST: ask `ai.suggest_details` once when `form.ai_chooses_priority` or no typed tags; apply priority only if `ai_chooses_priority`, tags only if none typed. Replace `_suggest_priority` and `_suggest_tags` with one helper. Keep the redirect and `save_m2m` order (tags need a saved entry).
- `tests/test_priority_suggestion.py`, `tests/test_tag_suggestion.py`, `tests/test_ai_mark.py` -- fixtures mock `ai.suggest_details` instead of the two old functions.
- `tests/test_ai.py` -- `suggest_priority` / `suggest_tags` tests (about lines 170-290) become `suggest_details` tests (good answer, bad priority keeps tags, bad tags keep priority, exception, no key).
- `tests/test_views.py:383-406` -- add form choices now `['', 'low', 'medium', 'high']` with blank selected; "defaults to Medium" still holds without a key.
- `docs/architecture.md` -- AI module lines name `suggest_details`.

## Tasks & Acceptance

**Execution:**
- [x] `src/entries/ai.py` -- add `suggest_details`, remove the two old functions and prompts -- one call instead of two
- [x] `src/entries/forms.py` -- blank "Let AI choose" choice on the add form only, `ai_chooses_priority` flag -- an explicit Medium stays Medium
- [x] `src/entries/views.py` -- one helper calling `suggest_details` once, applying only the parts the user left open -- user choice wins
- [x] `tests/` -- update the files in the Code Map; add the matrix cases (explicit Medium never asks the AI for priority; blank plus no tags makes one call; typed tags kept; both given makes no call)
- [x] `docs/architecture.md`, `docs/testing.md` (limitation line "two calls (up to 20 s)" becomes one call) -- keep docs true

**Acceptance Criteria:**
- Given the add form, when it loads, then the priority select shows "Let AI choose" first and selected, and the edit page shows no such option.
- Given a valid add with blank priority and no tags and a working AI, when it is saved, then Gemini is called once and both AI values are saved with their marks.
- Given an add with priority Medium, when it is saved, then the entry is Medium, not marked as AI, whatever the AI would answer.

## Design Notes

One function for both parts instead of two because the view always needs them together and each Gemini call costs up to 10 s; same shape as D9's quick-add answer, so the cleaning helpers are shared. When only one part is open, still one call; the other part of the answer is ignored.

## Verification

**Commands:**
- `.venv/bin/python -m pytest -q` -- expected: all tests pass

**Manual checks (if no CLI):**
- With a real key: add "Pay rent" with "Let AI choose" and no tags shows AI priority and tags; add with Medium shows Medium without an AI mark.

## Review Triage Log

Quick review (1 pass): 1 finding, patched.
- low, patch: docs/testing.md still listed "Picking Medium on purpose ... the AI may change it (S13)" as a known limitation, which this change fixes. Line removed.
