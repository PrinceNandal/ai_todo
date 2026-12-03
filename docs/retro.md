# Retrospective

Written on 3 Dec 2026 after all 18 stories were merged. Team: Prince Nandal, Vismay S Raj, Anush P Ashok.

## What worked

- **Small stories, one branch and one pull request each.** 18 stories (S1-S18) as GitHub issues with acceptance criteria, all merged; every backlog feature F1-F19 is done. Protected `main` meant nothing broke on the main branch.
- **Tests first-class.** Every story came with tests (176 passing). Tests caught real bugs: a flaky ordering test, a summary being wiped by a title edit, wrong assumptions in our own tests.
- **One place for AI calls.** All Gemini calls go through `entries/ai.py`, which returns `None` on any failure. When Gemini's free tier failed (often), the app still worked.
- **Releases as milestones.** v0.1.0 planning, v0.2.0 MVP, v0.3.0 first AI features gave clear checkpoints.
- **Fast delivery with AI.** The MVP, nine extra features and five AI features (client, quick add, summary, priority, tags) on Day 1.

## What did not work

- **Merge conflicts.** Parallel stories edited the same files (`views.py`, `list.html`, `base.html`, `test_views.py`) and caused merge conflicts in S7, S12, S13, S15 and S16. One stacked PR (#31) was closed when its base branch was deleted and had to be opened again.
- **Branches pushed without pull requests.** Several stories were pushed as branches only, so they waited unnoticed until someone looked.
- **Merged before clicking through.** Some PRs were merged with "clicked through in the browser" unticked; S11, S12 and S15-S18 were only checked by automated tests at first.
- **Unreliable AI service.** Gemini's free tier often answered with a server error, and a call can take up to 10 s (20 s when adding makes both a priority and a tag call).
- **A secret in the chat.** The API key was pasted into the AI chat once; it has to be replaced.
- **Uneven load.** Work was not spread evenly at first; stories had to be reassigned during the day, and two people once merged the same branch at the same time (S16).

## Next version (top 3)

1. **Split the code before parallel work:** separate templates/partials and view functions per feature, and agree who edits which file, to avoid conflicts.
2. **Definition of done for every PR:** PR opened (not just a branch), tests pass, one teammate clicks through in the browser, then merge.
3. **More robust AI:** run AI calls after the page responds (or show a "thinking" state), retry once on server errors, and let the user undo an AI choice (priority, tags).

## Action items

| Action | Owner | When |
|---|---|---|
| Click through S11, S12 and S15-S18; update `docs/testing.md` | Vismay | Day 2 |
| Final status column in `docs/backlog.md` (#45) | Vismay | End of Day 2 |
| Delete the old branch `feature/F18-ai-priority`; click through S18 | Anush | Day 2 |
| Tag v1.0.0 and submit on Moodle | Prince | By 18 Dec 2026, 23:59 |
