# Team decisions

One line per decision: date, decision, why, who.

- 2026-12-03: Use Claude Code instead of GitHub Copilot; BMAD skills linked from .agents/skills into .claude/skills (no reinstall). Why: team preference. Who: team.
- 2026-12-03: Single user, no login. Why: not required by the handout; keeps scope small. Who: team.
- 2026-12-03: One list of entries (a todo with an optional longer note) instead of separate note and todo types. Why: one model, one form, one list; simpler to build and test. Who: team.
- 2026-12-03: AI features via Google AI Studio (Gemini), Hugging Face as fallback; key in .env, app works without it. Why: structured output for natural-language quick add, one key for all AI features. Who: team.
- 2026-12-03: Out of scope: login, sharing, reminders, mobile, deployment. Why: no grading value, high effort. Who: team.
- 2026-12-03: Backlog estimates accepted as proposed: 45 points total, MVP 11 points; F15 split into F19 (AI client) + F15. Why: nothing above 8; AI plumbing shared by all AI features. Who: team.
- 2026-12-03: Team of 3 works on one laptop (mob programming, rotating driver); commits name the driver and pairs with Co-authored-by trailers. Why: one machine available; git history must still show who contributed. Who: team.
- 2026-12-03: Scope plan: skeleton (F6) on Day 1, rest of MVP in Sprint 1, F19 + F15 in Sprint 2 only if MVP is done. Why: one-laptop capacity is about 4-5 points per sprint. Who: team.
- 2026-12-03: Django 6.1 + SQLite, server-rendered templates, no JS framework. Why: ORM, migrations, forms, admin and test client built in; matches handout run steps; no DB server; least glue for beginners. Who: team.
- 2026-12-03: One Django app `entries`; all Gemini calls only in entries/ai.py, returning None on any failure so the view falls back to a plain add. Why: one place to mock in tests; app never breaks because of AI. Who: team.
- 2026-12-03: Tests with pytest + pytest-django; AI always mocked in tests. Why: short tests, no API cost or flakiness. Who: team.
- 2026-12-03: GitHub repo PrinceNandal/ai_todo (private); main protected: changes only via pull request, no force push. Why: handout rule one story = one branch = one PR, reviewed by a teammate. Who: team.
- 2026-12-03: Branch names: feature/F<id>-<short-name>, fix/<short-name>, docs/<short-name>, chore/<short-name>; merge with squash; delete branch after merge. Why: one tidy commit per story on main. Who: team.
- 2026-12-03: Version tags: v0.1.0 planning done (Day 1), v0.2.0 MVP works, v0.3.0 first AI feature, v1.0.0 submitted. Why: clear milestones in history and on GitHub releases. Who: team.
- 2026-12-03: MVP = S1-S5 (F6, F4, F1, F2+F5, F3; 11 pts); Sprint 2 = S6 + S7 (F19, F15; 8 pts); rest stays in backlog without issues. F2 and F5 merged into one story. Why: one-laptop capacity; F5 is checked by the same list page. Who: team.
- 2026-12-03: Story owners (driver): Prince S1, S4; Vismay S2, S5, S7; Anush S3, S6. Why: everyone drives at least two stories. Who: team.
- 2026-12-03: Stories tracked as GitHub issues #2-#8 (labels mvp / ai / later), not in BMAD's own ticket folders. Why: simple, visible to the grader, PRs close issues automatically. Who: team.
- 2026-12-03: Added S8 delete (Prince), S9 due date/time in form (Anush), S10 edit (Prince) as issues #14-#16. Why: Prince and Anush finished early while Vismay works on S5/S7; next items in backlog rank order. Who: team.
- 2026-12-03: Added S11 filter (Prince), S12 priority in form (Anush), S13 AI suggested priority (Anush), S14 AI note summary (Prince, stretch) as #21-#24, plus docs tasks D1 testing.md (Vismay) and D2 ai-reflection.md (everyone) as #25-#26. Why: S8 and S9 done; Vismay still on S5/S7, so he gets the lighter docs task. Who: team.
- 2026-12-03: Gemini model for the AI features: gemini-2.5-flash (free tier, AI Studio key in .env only). Why: fast, cheap, JSON output; checked with one real request. Who: team.
- 2026-12-03: All of S1-S14 merged; added the last backlog items as S15 search (Vismay), S16 sort (Anush), S17 manual tags (Prince), S18 AI auto tags (Anush) as #40-#43, plus D3 retro.md (everyone) and D4 backlog final status (Vismay) as #44-#45. S15 merges before S16 because both change the list view. Why: finish every open story before adding new ones; now every backlog feature has a story. Who: team.
- 2026-12-03: Next version after F1-F19 were done: F20 retry on Gemini server error (S19, Prince), F21 overdue highlight (S20, Prince), F22 quick add with AI priority and tags (S21, Anush), F23 show AI choices (S22, Anush), F24 filter counts (S23, Vismay), F25 clear done (S24, Vismay) as #53-#58, plus D5 README (#59, Prince). Why: taken from the retro's next-version list and the known limitations in testing.md; list.html merge order S20, S23, S24 to avoid conflicts. Who: team.
- 2026-12-03: F26 cleaner UI (S25, #73, Prince): plain CSS in base.html only, no CSS framework, CDN, JavaScript or Node.js. Why: the plain page did not look inviting; a framework would add a dependency and a build step for little gain. Who: team (Prince proposed).
- 2026-12-03: S26 (#75, Prince) from a BMAD UX designer (Sally) review of S25: took items 1-7 of 8 (busy buttons, done contrast, focus, touch size, AI badge text, search info, short example); skipped marking required fields. Busy buttons need a few lines of inline JavaScript in base.html, like the existing confirm dialogs. Why: a slow AI call could be sent twice and create duplicates. Who: Prince.
- 2026-12-04: Dark mode follows `prefers-color-scheme` with CSS color variables, no toggle or theme JavaScript. Why: respect the system setting without adding a control or dependency. Who: team.
