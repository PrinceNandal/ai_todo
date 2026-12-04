- source_plan: none
  summary: S35 (#89) user's own priority always wins and one AI call on the add form
  evidence: split from Prince's three-story request on 2026-12-04; built next, after D9
- source_plan: none
  summary: S38 (#92) accessible buttons, announced messages, visible AI meaning
  evidence: split from Prince's three-story request on 2026-12-04; built after S35

- S38 (#92) follow-up: flash messages are inside `role="status"`, but they come with a full page load, so some screen readers do not read them out. Fix: render an empty status region and insert the messages with JS just after load.
