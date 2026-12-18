# Notes & Todos – Team Project (Applied AI Coding)

Team project for the course. Build a simple **Notes & Todos web application** in **Python** (Django or another Python web framework), working in a small team with an AI coding assistant and the **BMAD method**.

> **Our team used Claude Code instead of GitHub Copilot.** The BMAD skills in `.agents/skills/` are linked to `.claude/skills/` so Claude Code can use them. See [docs/decisions.md](docs/decisions.md).

- **Must: web app.** A web application (Django or another Python web framework) running locally in the browser.
- **Must: minimum functions (MVP):** input, list, mark as done, persistent storage (database), saved entries shown automatically on start.
- **Bonus: AI features.** For example an LLM turns "I have to go shopping tomorrow at 4 p.m." into a todo with date, time and title; automatic tags; summaries of long notes.
- **Submission:** Fri 18 Dec 2026, 23:59, via Moodle, either as a **ZIP** of the project or a **link** to this repository. There is no presentation: the project and its documents are the deliverable (see section 5).

The goal is learning by doing, not a perfect app.

**Team:** Prince Nandal, Vismay S Raj, Anush P Ashok, Joshua Thomas K (joined 4 Dec).

## How to run the app

Needs Python 3.12 or newer (`python3 --version`). On Windows use `python` instead of `python3` and `.venv\Scripts\activate` instead of `source .venv/bin/activate`.

```bash
python3 -m venv .venv                # once: create the virtual environment
source .venv/bin/activate            # every new terminal
pip install -r requirements.txt      # once, and after requirements.txt changes
cp .env.example .env                 # optional: only needed for your own secret key or the AI features
cd src
python manage.py migrate             # creates/updates the database (src/db.sqlite3)
python manage.py runserver           # then open http://127.0.0.1:8000
```

Run the tests from the repo root (with the venv active): `pytest`

[![tests](https://github.com/PrinceNandal/ai_todo/actions/workflows/tests.yml/badge.svg)](https://github.com/PrinceNandal/ai_todo/actions/workflows/tests.yml) GitHub runs the same tests on every push and pull request, without a Gemini key.

Pull again later? Run `python manage.py migrate` (in `src/`) after every pull: new features can add database changes.

## What the app does

Add, list, edit, delete and mark entries done (open first, newest first; saved in SQLite and shown on start). Entries can have a note, due date and time, priority, tags and a checklist of steps (added on the edit page). "Duplicate" on the edit page copies an entry without its due date. Entries can repeat daily, weekly or monthly (marking one done creates the next) and can be pinned to the top; "Tomorrow" and "Next week" on the edit page move the due date. After any action the list keeps its filter, search and sort. The page is light; the "Dark" button in the header switches to dark mode (remembered in this browser); press `n` to quick add and `/` to search. Today is a dashboard (todos, hold-to-talk voice, recent notes) and Upcoming a board of the next 7 days; Calendar shows a whole month, one day per cell, with ‹ and › to move between months. Filter by open / done / all, search title, note and tags, sort by due date, click a tag to filter; overdue entries are marked. A line shows how many entries you finished today and this week. Every action shows a short message, and the buttons name their entry for screen readers.

## AI features (optional)

The app works fully without AI. With a Google AI Studio key it also offers:

- **Quick add:** "I have to go shopping tomorrow at 4 p.m." becomes an entry titled "go shopping", due tomorrow at 16:00, with a suggested priority and tags, all from one AI call. A message says what the AI set, and your typed text is kept in the note.
- **Summary** of long notes (Summarize button on notes of 300+ characters).
- **Suggested priority** and **automatic tags** when you add an entry with "Let AI choose" or without tags. A priority you pick yourself is never changed.
- **Suggest steps:** breaks an open task into 2 to 6 checklist steps.
- **Plan my day:** picks up to 3 open entries for today, each with a short reason (a simple plan by due date and priority without AI).
- **Weekly review:** `/review/` lists what you finished this week, what is overdue and what is due next week; "Write my review" adds 2 to 4 sentences. The lists work without AI.
- **Improve wording:** on the edit page, the AI suggests a clearer title; "Use it" fills the field, and nothing changes until you save.
- **Find todos in a note:** on the edit page of a long note, the AI lists up to 5 todos; "Add them" creates the entries.

### Get a free key and turn the AI on

1. Open [aistudio.google.com](https://aistudio.google.com) and sign in with a Google account.
2. Click **Get API key**, then **Create API key**, and copy it. The free tier is enough to try every feature.
3. In the project folder run `cp .env.example .env` (once), then open `.env` and fill in the two lines below.
4. Stop the server (Ctrl+C) and start it again with `python manage.py runserver`, so it reads the new key.
5. Open the app and try Quick add, for example "dentist tomorrow at 4 pm". The message under the form says "(AI)" when the key works. If it says "AI was not used", check the key and the internet connection.

Put your own key in `.env` (never commit it, never paste it into a chat, never send your `.env` file or a ZIP made from your working folder: it holds the key; `git archive -o ai_todo.zip HEAD` makes a ZIP without it):

```
GEMINI_API_KEY=your-key-from-aistudio.google.com
GEMINI_MODEL=gemini-2.5-flash
```

All AI calls go through `src/entries/ai.py`: at most 10 s per call, one retry when Gemini is busy, and on any failure the app falls back (the text is saved as typed, Medium priority, no tags, "summary not available", "steps not available"). Tests never call the real API.

**Voice (Today view, "Tap to talk"):** tap the button, speak, tap again to stop. It uses the browser's own speech recognition, so it needs Chrome, Edge or Safari and microphone permission. In Chrome the audio is sent to Google's speech service to turn it into text; the text then goes through quick add like a typed sentence. Other browsers show a note and the button stays off.

## Project documents

[Product brief](docs/product-brief.md) · [PRD](docs/prd.md) · [UX spec](docs/ux-spec.md) · [Epics](docs/epics.md) · [Backlog](docs/backlog.md) · [Architecture](docs/architecture.md) · [Stories](docs/stories.md) · [Testing](docs/testing.md) · [Retrospective](docs/retro.md) · [Decisions](docs/decisions.md) · [AI reflection](docs/ai-reflection.md)

## 1. Setup (Thursday 13:30, first workshop block; nothing to prepare in advance)

Check each tool (`code --version`, `git --version`, `python --version`, `node --version`, `uv --version`) and install what is missing: [VS Code](https://code.visualstudio.com) (latest), [Git](https://git-scm.com), [Python 3.11+](https://www.python.org), [Node.js 20+](https://nodejs.org) and [uv](https://docs.astral.sh/uv/getting-started/installation/) (BMAD helper scripts use it).

**GitHub Copilot in VS Code**

1. Open VS Code and sign in via the Copilot icon (top right) with the GitHub account that has your Copilot access.
2. Open Chat (`Ctrl+Alt+I` / `⌃⌘I`), pick **Agent** mode, and test: *"create hello.py that prints hello and run it"*.
3. If you get a quota or "sign-ups paused" message, tell the instructor right away and pair with a teammate.

**Get the project**

```bash
git clone <your-team-repo-url>
cd <your-team-repo>
python -m venv .venv
code .
```

The BMAD skills are already installed in `.agents/skills/` (installed with `npx bmad-method@7.1.0 install -m method -t github-copilot`). Do **not** reinstall or upgrade BMAD during the project.

**Run BMAD setup (in the workshop, kickoff session):**

1. In Copilot Chat (Agent mode) type `bmad setup`, then answer its questions together as a team (project name, language, tools, where to store planning documents). Use the defaults if unsure and note anything you change in `docs/decisions.md`.
2. **Only one person per team** (the "setup owner") runs it in the team repo, then commits and pushes the new `_bmad/` folder and any other generated files:
   ```bash
   git add -A && git commit -m "Run bmad setup" && git push
   ```
3. Everyone else runs `git pull` and then `bmad help` to confirm BMAD works in their own clone. Do **not** run `bmad setup` a second time in the same repo, or you will get merge conflicts.
4. Ask `bmad help` for the recommended next step and start with the analysis phase.

If `bmad setup` fails, check that `uv` and Node.js are installed (see Setup above) and tell the instructor.

## 2. Workflow

| Step (assignment) | What you do | BMAD helper (ask in chat) |
|---|---|---|
| 1. Requirements | Feature list, user value, story points, ranking → backlog | Analyst / PM agents, brainstorming |
| 2. Design | Web framework, data storage (database), pages and components | Architect agent |
| 3. Task division | MVP scope, who does what | PO agent, sprint planning |
| 4-5. Build & test | One story per person, review, tests | `bmad-build`, `bmad-code-review` |
| 6. Improve | Retrospective, next version | `bmad-retrospective` |

Ask `bmad help` at any point for the recommended next step. Skill names can differ slightly by version, so the help output is the source of truth.

## 3. Team rules

- **You decide, the AI proposes.** Story points, the architecture choice and the MVP scope must be decided and justified by the team. Write each decision down in `docs/decisions.md` (one line each).
- **Read every diff** before you accept or commit AI changes, and run the app.
- **One story = one branch = one pull request**, reviewed by a teammate.
- **Fresh chat per BMAD workflow.** Let the documents carry context, which also saves Copilot quota.
- Keep the app runnable for teammates: `requirements.txt`, a README section on how to start the web app (create venv, install, migrate, run server). Never commit `.venv` or `db.sqlite3`.
- Keep BMAD outputs (brief, backlog, architecture, stories) in `docs/` and commit them. You need them for the presentation.

## 4. Repository layout

```
.agents/skills/   BMAD skills (do not edit)
docs/             planning artifacts and decisions
src/              application code
tests/            tests
```

## 5. Deliverables (your project is the submission)

There is no presentation. Keep each document short (one page is enough).

| Deliverable | File | Minimum content |
|---|---|---|
| Working web app | repo root, `src/` | Runs locally; input, list, done, persistent storage, entries shown on start |
| Run instructions | `README.md`, `requirements.txt` | Create venv, install, migrate, start the server |
| Backlog | `docs/backlog.md` | Features with value, story points, rank; final status (done / partly / not done, why) |
| Architecture note | `docs/architecture.md` | Framework and storage choice with reasons, component diagram |
| Stories and task division | `docs/stories.md` | MVP stories, acceptance criteria, who owned what |
| Test evidence | `tests/`, `docs/testing.md` | Automated tests, acceptance checklist with results, known bugs |
| Retrospective | `docs/retro.md` | What worked, what did not, next version |
| Decision log | `docs/decisions.md` | One line per team decision |
| AI reflection | `docs/ai-reflection.md` | Each student: where AI output was accepted, changed or rejected |

Optional: product brief and lean PRD.

**How to submit:** upload a ZIP of the project folder to Moodle (include the `.git` folder so the history stays visible; leave out `.venv` and `db.sqlite3`), or submit a link to the repository (public, or add the instructor as collaborator; push everything first).
