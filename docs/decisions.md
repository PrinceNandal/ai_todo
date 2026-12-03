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
