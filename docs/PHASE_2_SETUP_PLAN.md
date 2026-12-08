# PHASE 2 SETUP PLAN (PLAN ONLY — NOTHING HERE HAS BEEN EXECUTED)

Status: **Approved 2026-12-07** (PD-4, DEC-031, DEC-032): Python 3.13, no DOCX dependency. Execution begins at build step 1; results are recorded in `DEVELOPMENT_PROGRESS.md`. No package has been installed, no virtual environment has been created, and no global Python or Anaconda installation has been touched.

Purpose: define exactly what "Phase 2: Foundation and environment setup" will do, so the human can approve it and an AI assistant can execute it without improvising.

---

## 1. Preconditions (checked before any command runs)

| # | Check | How | Stop if |
|---|---|---|---|
| 1 | Python 3.13 is available as a real install (not a Conda shim) | `py -0p` lists versions; `python --version` in a plain shell | Only Conda Python exists (ask: OQ-1) |
| 2 | The project root is the intended folder | `pwd` must be the project root; if wrong, stop (PROJECT_RULES B5) | Path differs from the approved location |
| 3 | No `.venv/` already exists | `ls -d .venv` yields nothing | A `.venv` exists (inspect before touching) |
| 4 | The folder contents match `FOLDER_STRUCTURE.md` | Directory listing | Unexpected source files appear |
| 5 | Internet is available for this one-time install | Human confirms | No internet (setup cannot proceed) |
| 6 | The human has approved the dependency list in §3 | Explicit approval recorded | Not approved |

## 2. Ordered steps

1. **Record the baseline** for the "global Python untouched" gate: `python -m pip list > data/logs/pip-baseline.txt` (a record only; nothing installed).
2. **Create the project virtual environment inside the project:** `python -m venv .venv`.
3. **Activate it in that shell only:** `source .venv/Scripts/activate` (Git Bash on Windows) and confirm `which python` points inside `.venv`.
4. **Upgrade packaging tools inside the venv only:** `python -m pip install --upgrade pip`.
5. **Install pinned dependencies:** `python -m pip install -r requirements.txt`.
6. **Install dev dependencies:** `python -m pip install -r requirements-dev.txt`.
7. **Freeze exact versions:** `python -m pip freeze > requirements.lock.txt` (record, do not hand-edit).
8. **Create `.gitignore`** covering `.venv/`, `data/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `*.db`, `*.log`, `.env`.
9. **Create configuration module and health endpoint** (`app/config.py`, `app/main.py`, `app/api/health.py`) per `API_CONTRACT.md` §3.1.
10. **Verify:** server starts on `127.0.0.1`, `GET /api/v1/health` returns the documented shape, `pytest` runs with one health test.
11. **Prove the global environment is untouched:** `python -m pip list > data/logs/pip-after.txt` using the *global* interpreter, then diff against the baseline. The only expected difference is none.
12. **Record** the executed commands, versions, and results in `DEVELOPMENT_PROGRESS.md`, then **stop** for human approval.

## 3. Proposed dependencies (each needs approval)

### 3.1 Runtime (`requirements.txt`)

| Package | Why | Alternative rejected | Notes |
|---|---|---|---|
| `fastapi` | Web framework, validation, OpenAPI | Flask (no built-in validation), Django (too large) | Pulls `starlette`, `pydantic`, `anyio` |
| `uvicorn` | ASGI server | Hypercorn, waitress | Use the standard (non-`uvloop`) build on Windows |
| ~~`python-docx`~~ | **Not installed.** DOCX is out of v1 (DEC-032, OQ-6 answered) | Manual XML parsing (fragile) | Revisit only with a new decision entry |

Explicitly **not** dependencies: any ORM, any ML/NLP library, any HTTP client, any telemetry SDK, any CSS/JS framework, any icon/font package.

### 3.2 Development (`requirements-dev.txt`)

| Package | Why | Alternative |
|---|---|---|
| `pytest` | Test runner (DEC-017) | `unittest` |
| `httpx` | Required by FastAPI's `TestClient` | none |
| `ruff` | Optional formatter/linter (OQ-8) | none / no dev linting |

Expected total installed size: well under the `PS-02` limit of 500 MB; recorded after install.

## 4. Configuration defaults (created in Phase 2)

| Key | Default | Notes |
|---|---|---|
| `host` | `127.0.0.1` | Never `0.0.0.0` (PROJECT_RULES B9) |
| `port` | `8000` | If busy, try 8001–8010 and log the chosen port |
| `max_words` | `50000` | `API_CONTRACT.md` §1 |
| `max_chars` | `500000` | Same |
| `chunk_words` | `2000` | Internal |
| `long_sentence_words` | `30` | `FR-014` |
| `repetition_window` | `20` | `FR-012` |
| `debounce_ms` | `600` | Frontend default |
| `request_timeout_s` | `60` | Returns 504 `TIMEOUT` |
| `db_path` | `data/writenatural.db` | OD-9 |
| `log_dir` | `data/logs` | Never logs user text |

Thresholds live in one module and are documented; changing a default that affects output is a "significant change" (`AI_WORKFLOW.md` §4.1).

## 5. What Phase 2 must NOT do

- No analysis, rewrite, grammar, or database logic (those are later phases).
- No frontend beyond what is needed to prove static file serving is wired.
- No `pip install` outside `.venv`.
- No modification of global Python, Conda environments, PATH, or system settings.
- No `git init`, `git commit`, or `git push` without approval (OQ-7).
- No new dependency beyond §3.1 and §3.2.

## 6. Exit gate

| Check | Pass condition |
|---|---|
| Virtual environment | `.venv/Scripts/python.exe` exists and is used by the running server |
| Server | Starts on `127.0.0.1`, shuts down cleanly |
| Health | `GET /api/v1/health` → 200 with `status`, `version`, `database` |
| Tests | `python -m pytest` → at least 1 passing test, 0 failures |
| Global Python | `pip list` diff is empty |
| Files | Only the files listed in the approved proposal were created |
| Docs | `DEVELOPMENT_PROGRESS.md` updated; deviations recorded |

## 7. Rollback

If setup fails: deactivate the shell, delete `.venv/` only, keep `requirements*.txt` and the planning documents, record the failure in `DEVELOPMENT_PROGRESS.md` §5, and report. Never "fix" a broken global interpreter.
