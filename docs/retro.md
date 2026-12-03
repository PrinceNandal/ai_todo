# Retrospective

> **Draft** written on Day 1 (3 Dec 2026) from the project history, to be discussed and finished together in the Day 2 retro block. Change anything the team sees differently.

## What worked

- **Small stories, one branch and one pull request each.** 18 stories (S1-S18) planned as GitHub issues with acceptance criteria; every PR closed its issue. Protected `main` meant nothing broke on the main branch.
- **Tests first-class.** Every story came with tests (141 passing). Tests caught real bugs: a flaky ordering test, a summary being wiped by a title edit, wrong assumptions in our own tests.
- **One place for AI calls.** All Gemini calls go through `entries/ai.py`, which returns `None` on any failure. When Gemini's free tier failed (often), the app still worked.
- **Releases as milestones.** v0.1.0 planning, v0.2.0 MVP, v0.3.0 first AI features gave clear checkpoints.
- **Fast delivery with AI.** MVP plus six extra stories and three AI features on Day 1.

## What did not work

- **Merge conflicts.** Parallel stories edited the same files (`views.py`, `list.html`, `base.html`, `test_views.py`) and caused four merge conflicts (S7, S12, S13, S15). One stacked PR (#31) was closed when its base branch was deleted and had to be opened again.
- **Branches pushed without pull requests.** Several stories were pushed as branches only, so they waited unnoticed until someone looked.
- **Merged before clicking through.** Some PRs were merged with "clicked through in the browser" unticked; S11 and S12 still have no manual check.
- **Unreliable AI service.** Gemini's free tier often answered with a server error, and a call can take up to 10 s.
- **A secret in the chat.** The API key was pasted into the AI chat once; it has to be replaced.
- **Uneven load.** Work was not spread evenly at first; stories had to be reassigned during the day.

## Next version (top 3)

1. **Split the code before parallel work:** separate templates/partials and view functions per feature, and agree who edits which file, to avoid conflicts.
2. **Definition of done for every PR:** PR opened (not just a branch), tests pass, one teammate clicks through in the browser, then merge.
3. **More robust AI:** run AI calls after the page responds (or show a "thinking" state), retry once on server errors, and let the user undo an AI choice (priority, tags).

## Action items

| Action | Owner | When |
|---|---|---|
| Replace the Gemini API key in AI Studio | Prince | Before submission |
| Click through S11, S12 and S15-S18; update `docs/testing.md` | Vismay | Day 2 |
| Final status column in `docs/backlog.md` (#45) | Vismay | End of Day 2 |
| Delete the old branch `feature/F18-ai-priority` | Anush | Day 2 |
