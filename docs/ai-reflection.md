# AI reflection

## Vismay

- **Accepted:** For S5 (#6), I accepted the AI-drafted POST-only done/undo route, controls, and focused tests after the tests passed (24 passed at that point).
- **Changed:** I changed the delivery plan from pushing directly to `main` to using a feature branch, following the repository's protected-main rule.
- **Rejected:** Once I found that S5 had already landed on `main` through another PR, I did not try to merge a duplicate implementation.

## Prince

**How I used AI:** I used Claude Code (instead of Copilot) with the BMAD skills: the analyst, architect and product-owner agents for planning, and `bmad-build` for my stories. It also set up the GitHub repo, issues and releases with the `gh` CLI, and reviewed and merged my teammates' pull requests with me.

| Story | PR | What the AI produced | What happened to it |
|---|---|---|---|
| S1 Skeleton | #10 | Django project, settings from `.env`, smoke test, README run steps | Accepted after its own review found a bug (below) |
| S4 List on start | #18 | List page, ordering, empty message, tests | Accepted after a fix to a flaky ordering test |
| S8 Delete | #19 | POST-only delete with confirm, tests | Accepted as written |
| S10 Edit | #30 | Edit page reusing the add form, tests | Accepted; one test was wrong, not the code |
| S11 Filter | #32 | Open / Done / All links, tests | Accepted as written |
| S14 AI note summary | #34 | `summarize_note`, new field and migration, tests | Changed before merge (below) |

**Accepted:** The planning proposals: Django + SQLite, the ranked backlog (I accepted it as proposed), splitting the big AI story into "AI client" and "quick add", one GitHub issue per story, and version tags. Most story code was accepted after the tests passed.

**Changed:**
- In S1 the AI's own review found that `DJANGO_DEBUG=true` (lower case) switched debug off; it was changed to ignore case.
- In S4 the ordering test could fail at random when two entries had the same timestamp; the model ordering got `-id` as a tie-breaker.
- In S14 the first version cleared a stored summary when only the title was edited, because the browser sends `\r\n` line endings and the form trims spaces. A test caught it, and the check now compares the words of the note.
- Issue texts it generated had wrong links (placeholders like "#S1" and one link to a PR instead of an issue); we corrected them.
- Teammates' work was changed when merging: I had the AI resolve merge conflicts in S12, S13 and S7, and update Vismay's `testing.md` with the S7 result and the S11-S14 rows.

**Rejected:**
- The AI tried to read my stored GitHub credentials to create the repo. This was blocked, and I installed and logged in to the `gh` CLI myself instead.
- It tried to delete Anush's old branch from a closed PR. This was blocked as destructive, so the branch was left for Anush to delete.
- No direct pushes to `main`: everything went through a branch and a pull request, also the AI's own work.

**What testing showed:** All 122 tests pass, with the AI mocked. Real Gemini calls (`gemini-2.5-flash`, free tier) often failed with a server error: quick add worked on the third try, the summary on the second. The fallback always worked, so the app never broke, but the AI features are less reliable than the tests suggest.

**What I would do differently:**
- I pasted the API key into the chat. It must only go into `.env`; I will delete the key in AI Studio and create a new one.
- The AI merged pull requests very fast. Some were merged with "clicked through in the browser" still unticked, so manual checks of S11 and S12 are still open. Next time a person clicks through every feature before merging.
- Parallel stories touched the same files (`views.py`, `base.html`, `test_views.py`) and caused three merge conflicts. Smaller files, or agreeing first who edits which file, would avoid that.

## Anush

**How I used AI:** I used Claude Code for my stories. It wrote the code and tests, ran them, and prepared the commits and pull requests.

| Story | PR | What the AI produced | What happened to it |
|---|---|---|---|
| S3 Add an entry | #12 | Add form, empty-title error, redirect after saving, tests | Reviewed by Prince and merged |
| S6 AI client | #13 | `entries/ai.py` with a 10 s limit and fallback, mocked tests | Merged after a review comment from Prince |
| S9 Due date and time | #20 | Date and time pickers, tests | Approved by Prince and merged |
| S12 Priority | #29 | Priority menu, tests | Approved by Prince, who resolved a merge conflict with the edit story |
| S13 AI suggested priority | #33 | Priority suggestion, tests that cannot use a real key | Approved by Prince, who resolved a merge conflict with the summary story |

**What testing showed:** mocked tests passed, but real Gemini calls were less reliable. With `gemini-2.5-flash`, a quick-add call took 1.0 s, a priority call took 8.9 s, and another failed with a server error after 9.9 s. The app's fallback covers such failures. A known limit of S13 is that choosing Medium on purpose looks the same as keeping the default, so the AI may change it.

**Accepted:** I accepted the code for my stories as the AI wrote it.

**Changed or rejected:** I did not change or reject any of that code.

**How I checked the AI's work:** I read the diffs and relied on review on GitHub.

**What I would do differently:** I would read the diffs before opening a pull request, click through each feature in the browser before asking for review, and keep API keys only in `.env`, never pasting them into a chat.

## Joshua

*Drafted on 2026-12-18 by Prince with Claude Code from the git history, because Joshua joined late (4 Dec) and the deadline is today. It records only what the repository shows. Joshua can still add his own words.*

**What the repository shows:** Joshua worked with an AI assistant on the visual and quality side of the app, in two merged pull requests on 2026-12-04, and took over two items when he joined (decision log, 2026-12-04).

| Story | PR | What was produced | What happened to it |
|---|---|---|---|
| S39-S42 Clearer colours, Clear done, delete confirm, dark mode, keyboard shortcuts, first-run help | #143 | Red only for overdue, no Medium chip, delete confirm that names the entry, dark mode, shortcuts, a first-run help box, with tests | Reviewed and merged |
| Tempo visual foundation | #155 | The shared colours, type and spacing used by the later redesign (Today, Upcoming, All todos) | Reviewed and merged; Prince's later stories (S45-S60) build on it |
| D10 CI runs pytest | #95 | GitHub Actions workflow that runs the tests on every push and pull request | Merged; every pull request since has been checked by it |

- **Accepted:** the AI-written code and tests in #143 and #155, merged after review and a passing test run.
- **Changed:** the first Tempo rows and colours from #155 were reworked later in the project (Today in S55-S57, Upcoming in S59, All todos in S60), so the foundation was kept but its first list design was replaced. Dark mode from #143 became a header switch, with light as the default (S58).
- **Rejected:** nothing is recorded in the repository for Joshua. *Joshua may add one if he remembers a suggestion he turned down.*
- **What the record shows about how he used AI (written on his behalf by Prince, not in his words):** he let the AI write code and tests but merged only after the tests passed, and D10 made that rule automatic: every push and pull request now runs `pytest` on GitHub, so AI-written changes are checked before they reach `main`.

## Shared conclusion

- **AI made us fast.** All 14 stories (S1-S14), 122 tests and two releases (v0.2.0 MVP, v0.3.0 AI features) were done on Day 1. Without AI we would have finished the MVP at most.
- **Tests and review caught what the AI got wrong.** The bugs we found (debug setting, flaky ordering test, summary cleared on a title edit, wrong issue links) were found by tests or by a review step, not by reading the first answer. AI output is a proposal, not a result.
- **The AI is only as reliable as the service behind it.** Gemini's free tier often failed. Because every AI call goes through `ai.py` and falls back safely, the app never broke. We would design every AI feature like this again.
- **People must still own the decisions and the checks.** Pull requests were sometimes merged before anyone clicked through them, and an API key was pasted into a chat. Next time: one person clicks through each feature before merging, keys only in `.env`, and we agree who edits which file to avoid merge conflicts.
