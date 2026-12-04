# Architecture

Notes & Todos: a single-user web app that runs locally in the browser. Scope and ranking: [backlog.md](backlog.md). Decisions: [decisions.md](decisions.md).

## 1. Stack and why

| Choice | Decision | Why | Ruled out |
|---|---|---|---|
| Framework | **Django 6.1** | Database layer, migrations, forms, admin and test client built in; the handout's run steps (`migrate`, `runserver`) are Django commands; least glue code for a beginner team | Flask (add your own database layer, migrations and forms), FastAPI (built for JSON APIs, not HTML pages) |
| Database | **SQLite** (`db.sqlite3`, not committed) | Built into Python, no server to install, persists across restarts; enough for one user | PostgreSQL/MySQL (a server to run for no benefit here) |
| Pages | **Django templates + plain HTML forms**, a little CSS, no JavaScript framework | One language, no build step, every page works with a normal form post | React/Vue (second toolchain, API layer needed) |
| AI | **Google AI Studio (Gemini)** via the `google-genai` SDK; Hugging Face as fallback | Structured JSON output for quick add; one key for all AI features | Running a local model (too heavy for laptops) |
| Config | **`.env`** read with `python-dotenv` | Keeps the API key and secret key out of git | Hard-coded keys |
| Tests | **pytest + pytest-django** | Short tests, Django test client and test database included | Only manual testing |

Requires Python 3.12+ for Django 6.x (checked: installs and runs on the team laptop's Python 3.15).

## 2. Components

```mermaid
flowchart LR
    B[Browser] -- HTML form posts --> U[urls.py]
    U --> V[views.py]
    V --> F[forms.py<br/>EntryForm]
    V --> M[models.py<br/>Entry]
    M --> DB[(SQLite<br/>db.sqlite3)]
    V --> T[templates/<br/>list, edit]
    V -- quick add, summary,<br/>priority, tags --> A[ai.py]
    A -- key from .env --> G[Gemini API]
    A -. no key or error .-> V
```

The `entries` app holds everything. Only `ai.py` talks to the internet; when it returns `None`, the view falls back (see section 4).

## 3. Folder layout

```
src/
  manage.py
  config/            settings.py, urls.py   (project settings)
  entries/           the one Django app
    models.py  forms.py  views.py  urls.py  ai.py  admin.py  backup.py (S52)
    templates/entries/   base.html  list.html  edit.html  backup.html
    migrations/
tests/               test_models.py  test_views.py  test_ai.py
pytest.ini           DJANGO_SETTINGS_MODULE = config.settings, pythonpath = src
requirements.txt     pinned versions
.env                 (not committed)  .env.example (committed)
```

## 4. Contracts: what every builder must follow

**Entry model** (F1-F5, F9, F12): one table.

| Field | Type | Notes |
|---|---|---|
| `title` | text, max 200, required | |
| `note` | long text, optional | F17 summarises this |
| `done` | yes/no, default no | F3 |
| `due_date` | date, optional | F9; separate fields so "tomorrow" works without a time |
| `due_time` | time, optional | F9 |
| `priority` | `low` / `medium` / `high`, default `medium` | F12 |
| `created_at`, `updated_at` | set automatically | Default order: open first, then newest |

Tags (F13, F16) are a later addition (their own table); not designed until the team commits to them.

**Pages and URLs** (`name=` in brackets; templates and tests use the names, never hard-coded paths):

| Method + path | Does | Feature |
|---|---|---|
| `GET /` (`entry_list`) | List + add form; `?status=open\|done\|all` filter | F2, F5, F10 |
| `POST /` (`entry_list`) | Create entry, redirect to `/` | F1 |
| `POST /<id>/toggle/` (`entry_toggle`) | Flip `done` | F3 |
| `GET/POST /<id>/edit/` (`entry_edit`) | Edit form | F7 |
| `POST /<id>/duplicate/` (`entry_duplicate`) | Copy the entry (open, no due date, steps unticked), open the copy | F54 |
| `POST /<id>/delete/` (`entry_delete`) | Delete | F8 |
| `POST /quick-add/` (`entry_quick_add`) | Text through AI to new entry | F15 |
| `GET/POST /review/` (`entry_review`) | The week in three lists; POST adds an AI review, saves nothing | F52 |

Every change is a `POST` with CSRF and ends in a redirect (no double submit on refresh).

**AI module** (`entries/ai.py`) (F19): the only place that calls Gemini.
- `parse_quick_add(text, today) -> dict | None`: one Gemini call returns `{"title", "due_date", "due_time", "priority", "tags"}` (dates and times ISO strings or null). Today's date goes in the prompt so "tomorrow" resolves correctly. A bad priority or bad tags come back as `None` without losing the rest; the view makes no further AI calls for quick add.
- Thinking is turned off (`thinking_budget=0`) for gemini-2.5-flash models only; gemini-2.5-pro and gemini-3.x reject that setting, so they keep their default.
- `summarize_note(note) -> str | None`: one call, used by the note summary.
- `suggest_details(title, note) -> dict | None`: one call returns `{"priority", "tags"}` for the normal add form; a bad priority or bad tags come back as `None` without losing the other part. The view asks only when the user chose "Let AI choose" for priority or typed no tags, and uses only the parts the user left open: a chosen Low, Medium or High and typed tags always win.
- `suggest_steps(title, note) -> list | None`: one call returns 2-6 short steps, saved as subtasks by "Suggest steps" (S30); nothing is saved when it returns `None`.
- `find_todos(note) -> list | None`: one call returns 0-5 short todo titles hidden in a long note (S49). The titles wait in the session and become open entries only on "Add them"; each gets the note line `From: <entry> (found by AI)`. `None` shows "Not available right now" and saves nothing.
- `weekly_review(week) -> str | None`: one call gets the three lists of `/review/` (done this week, overdue, due next week; title, priority and due date, no notes) and returns 2-4 sentences (S51). Shown, never saved; `None` shows "Review not available right now." above the lists.
- `improve_title(title) -> str | None`: one call returns a clearer title of at most 80 characters (S54). The edit page shows it next to the title with "Use it" (fills the field) and "Keep mine"; nothing is saved before Save. `None` shows "Not available right now".
- Returns `None` when the key is missing, the call fails or times out (10 s), or the answer is not valid JSON. **The view then saves the raw text as the title.** The app never shows an error page because of AI.
- Key and model name come from `.env`: `GEMINI_API_KEY`, `GEMINI_MODEL`. Tests never call the real API (mock `ai.py`).

## 5. Settings and running

- `.env.example` lists `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `GEMINI_API_KEY`, `GEMINI_MODEL`; `settings.py` has safe local defaults when `.env` is missing.
- `TIME_ZONE = "Europe/Berlin"`, `USE_TZ = True` (team to confirm the time zone).
- Run: `python3 -m venv .venv` → `source .venv/bin/activate` → `pip install -r requirements.txt` → `cd src` → `python manage.py migrate` → `python manage.py runserver` → open http://127.0.0.1:8000.
- Tests: `pytest` from the repo root.

### Security (D12)

The app runs on one computer for one person, over plain HTTP on 127.0.0.1. What is protected, and how:

- **Changes need POST and CSRF.** Every view that changes data has `require_POST` (a GET gets 405), and every form has `{% csrf_token %}` with Django's CSRF middleware on; nothing is `csrf_exempt`. `tests/test_security.py` fails if a new action URL accepts GET.
- **Redirects stay inside the app.** Views redirect to named URLs, or to the `next` value the list sends (S33) only after `url_has_allowed_host_and_scheme` accepts it for this host; an outside or `javascript:` target falls back to the list (`tests/test_safe_next.py`).
- **Text is escaped.** Templates never use `|safe` or `mark_safe`. AI answers, imported backups and user text are shown with Django's auto-escaping; the one HTML message (quick add, `format_html`) escapes the title.
- **AI answers are data.** Prompts say the user's text is data, not instructions; every answer is checked (types, lengths, known ids) before anything is saved, and a bad answer saves nothing.
- **Secrets stay out of git.** `.env` and `db.sqlite3` are in `.gitignore`. With `DJANGO_DEBUG=False` the app refuses to start without its own `DJANGO_SECRET_KEY`, because the dev key is public.
- **Uploads are limited.** A backup import (S52) is refused above 1 MB and checked completely before one transaction saves it.
- **Hosts.** `ALLOWED_HOSTS` is only `localhost` and `127.0.0.1`.

Not done, because the app is local and HTTP only (`manage.py check --deploy` warnings W004, W008, W012, W016): HSTS, HTTPS redirect, secure-only cookies. They are needed before the app is ever put on a server. `mail.E001` (console email backend) does not matter: the app sends no email. `/admin/` has no user until someone runs `createsuperuser`.

## 6. Risks

| Risk | Mitigation |
|---|---|
| Gemini free tier limits or format changes | Fallback contract above; model name in `.env`, not in code |
| LLM gets relative dates wrong | Pass today's date; check returned dates parse; tests cover "tomorrow 4 p.m." with a mocked answer |
| Teammates' Python older than 3.12 | One shared laptop today; README states Python 3.12+ |
