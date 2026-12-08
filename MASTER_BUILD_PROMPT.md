# MASTER BUILD PROMPT — WriteNatural

**Status: Proposed, pending human approval. This file authorizes no work by itself.**
No application code may be written until the human approves this document *and* build step 1.

**What this file is:** a pack of **12 self-contained, copy-paste prompt blocks** (build steps 0–11). You paste **one block** into a fresh AI chat, the assistant does that step and stops. You review the report, approve, then paste the next block.

---

## 1. Shared context (already inside every block — do not paste this section separately)

WriteNatural is a **local, offline-first English writing assistant**. A user types or pastes text, sees an analysis, receives improvement suggestions, reviews each one in a before/after comparison, accepts or rejects them, and saves documents with full version history.

It is **not** an AI-detector evasion tool and never will be. No text is sent to any server, model, or API. All processing happens in a Python process on the user's own computer. Nothing in the user's text changes without an explicit Accept.

### 1.1 Non-goals (permanent, do not "helpfully" add)

- Detector evasion, "undetectable" output, or any feature justified by detector scores.
- Cloud processing, accounts, login, sync, telemetry, analytics, update checks, CDNs.
- Large language models or anything requiring a GPU (v1).
- Microservices, queues, Docker, Kubernetes, ORMs, frontend frameworks, build tooling.
- Languages other than English; plagiarism checking; real-time collaboration; mobile or desktop packaging.

### 1.2 Fixed technical stack (do not substitute)

| Area | Decision |
|---|---|
| OS target | Windows 11, 8 GB RAM |
| Language | Python 3.13 (64-bit) in a project-local `.venv` — never global Python or Conda (DEC-031) |
| Backend | FastAPI + Uvicorn, bound to `127.0.0.1` |
| Frontend | HTML5, CSS3, vanilla JS ES modules, no build step |
| Database | SQLite via stdlib `sqlite3`, raw SQL inside repositories |
| Text processing | Deterministic rule-based Python, no ML |
| Tests | pytest (+ FastAPI `TestClient`, `httpx`) |
| Word files | `python-docx`, only if DOCX is approved |
| Architecture | Modular monolith, layered (§1.4) |

Dependencies are limited to `fastapi`, `uvicorn`, optional `python-docx`, and dev-only `pytest`, `httpx`, optional `ruff`. Any addition needs a `DECISIONS.md` entry and human approval.

### 1.3 Hard constraints

1. One local user, one machine, one process. No auth.
2. No outbound network request at runtime. Setup may install packages once.
3. Text limit: 50,000 words / 500,000 characters per request.
4. Original text is immutable; edits produce new versions.
5. Logs never contain user text, titles, or protected terms.
6. Everything must work with the network adapter disabled (after setup).
7. The app must stay responsive and usable on 8 GB with a browser open.

### 1.4 Architecture (fixed — not a design choice for the assistant)

```
Browser (HTML/CSS/vanilla JS)  --HTTP JSON, 127.0.0.1 only-->  Uvicorn + FastAPI
                                                                  |
                                              api/ (routers) -> services/ -> core/
                                                                  |
                                                     repositories/ -> SQLite file
```

| Layer | May call | Must never |
|---|---|---|
| Frontend | API only | contain analysis logic, touch SQL, load external assets |
| `app/api/` | `services/` | contain business rules or SQL |
| `app/services/` | `core/`, `repositories/`, `db/` | know about HTTP |
| `app/core/` | other core modules | do I/O of any kind |
| `app/repositories/`, `app/db/` | SQLite | contain text-processing logic |

Every rule is an isolated plug-in: `rule_id`, input text + tokens + protected spans, output findings/suggestions; a failing rule is skipped and reported (never fatal).

### 1.5 Authoritative documents

| Need | Document |
|---|---|
| Purpose, scope, ethics, roadmap, exit criteria | `PROJECT_CHARTER.md` |
| Mandatory rules | `PROJECT_RULES.md` |
| Requirement IDs and priorities | `REQUIREMENTS.md` |
| Layer responsibilities and data flow | `ARCHITECTURE.md` |
| Exact paths, naming, file layout | `FOLDER_STRUCTURE.md` |
| Colors, type, components, accessibility | `DESIGN_SYSTEM.md` |
| Endpoints, payloads, error shape, offsets | `API_CONTRACT.md` |
| Tables, indexes, constraints, migrations, recovery | `DATABASE_SCHEMA.md` |
| Targets, measurement method, evidence rules | `PERFORMANCE_REQUIREMENTS.md` |
| Privacy promises, threats, controls | `SECURITY_PRIVACY.md` |
| Test levels, fixtures, meaning-preservation QA | `TESTING_STRATEGY.md` |
| Collaboration protocol and report template | `AI_WORKFLOW.md` |
| Decision log | `DECISIONS.md` |
| Unresolved questions (ask, do not guess) | `docs/OPEN_QUESTIONS.md` |
| Term definitions | `docs/GLOSSARY.md` |
| Phase 2 setup detail | `docs/PHASE_2_SETUP_PLAN.md` |
| What actually exists / what was verified | `DEVELOPMENT_PROGRESS.md` |

If this file and another document conflict: `PROJECT_RULES.md` wins, then §5 of this file, then `ARCHITECTURE.md`. Report the conflict; do not silently pick.

---

## 2. How to use this pack

1. **One block = one chat = one build step.** Never paste two blocks together and never let the assistant continue past the gate.
2. **Order is 0 → 11.** Paste block 0 first; it produces no code.
3. Paste block *N* only when step *N–1* is marked ✅ in `DEVELOPMENT_PROGRESS.md` **and** the human approved it.
4. Each block already contains: project context, fixed stack, files to read, the task, the acceptance gate, the rules, and the required finish. **Do not delete the CONTEXT, RULES or FINISH paragraphs** — they are what stops the assistant drifting.
5. If your assistant cannot open the repository, paste §1 (shared context) and the block's read-first documents along with the block.
6. When the block ends, the assistant must stop and report. You approve, then paste the next block.
7. If a step reports BLOCKED, do not paste the next block. Resolve the blocker (often an open question in `docs/OPEN_QUESTIONS.md`) first.

---

## 3. Phase map (normative — DEC-019)

Two numbering schemes are official and intentionally different:

- **Project phases 1–9** — roadmap units with gates, defined in `PROJECT_CHARTER.md` §7.
- **Build steps 0–11** — the granular sequence you execute, one per block in §4.

| Build step | Project phase | Name |
|---|---|---|
| 0 | — | Pre-development verification |
| 1 | 2 | Environment and foundation |
| 2 | 2 | Backend foundation |
| 3 | 3 | Text processing core |
| 4 | 4 | Rule-based rewriter |
| 5 | 5 | Grammar and vocabulary |
| 6 | 6 | Frontend and design |
| 7 | 7 | Database and document management |
| 8 | 6 + 7 | Integration |
| 9 | 8 | Testing and QA |
| 10 | 8 | Performance |
| 11 | 9 | Release and college demonstration |

A project phase with two build steps is complete only when **both** steps pass. Approval of the phase happens at the gate that closes its last step.

---

## 4. The blocks

Copy the fenced text of exactly one block into a new chat. Everything the assistant needs is inside it.

---

### BLOCK 0 — Build step 0: Pre-development verification (no code)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, ARCHITECTURE.md, DEVELOPMENT_PROGRESS.md, FOLDER_STRUCTURE.md, docs/PHASE_2_SETUP_PLAN.md, docs/OPEN_QUESTIONS.md, MASTER_BUILD_PROMPT.md §1, §3, §5. DECISIONS.md is the decision log. Anything in docs/OPEN_QUESTIONS.md marked blocking must be asked, never guessed.

YOUR TASK — Build step 0, "Pre-development verification". Nothing is built in this step.
1. List every file and directory in the project root. Confirm only documentation, docs/, and empty skeleton folders exist.
2. Verify each document referenced in MASTER_BUILD_PROMPT.md §1.5 exists.
3. Report Python availability (py -0p, python --version) WITHOUT installing, creating a venv, or modifying anything. Record the interpreter path and whether it is Conda.
4. Check that the project path has no trailing spaces, that OneDrive is not locking data/, and that port 8000 is free.
5. List the blocking open questions (OQ-1, OQ-6, OQ-13, OQ-14) and state which are answered.
6. Produce a plan for build steps 1 and 2: exact commands, exact files, expected outputs, and rollback.

ACCEPTANCE GATE — all must pass with evidence:
[ ] No source code exists; no dependency installed; no .venv created.
[ ] Every required document accounted for (present, or explicitly approved as deferred).
[ ] Python version and interpreter path recorded; Conda risk identified.
[ ] Blocking questions answered by the human, not assumed.
[ ] A written plan for build steps 1-2 approved.

OUT OF BOUNDS: creating .venv, installing anything, writing any app/*.py file.

RULES: one build step only — never start the next one. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; no fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: write the findings into DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail and the exact commands you ran. Then STOP and wait for human approval. Do not start build step 1.
```

---

### BLOCK 1 — Build step 1: Environment and foundation (project phase 2)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md (Part B), ARCHITECTURE.md §8, API_CONTRACT.md §3.1, FOLDER_STRUCTURE.md, docs/PHASE_2_SETUP_PLAN.md, DECISIONS.md, docs/OPEN_QUESTIONS.md (OQ-1, OQ-7, OQ-8, OQ-10), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 1, "Environment and foundation" (project phase 2). Build steps 0 and 1 only; no text processing, no database schema, no styling.
1. Record the global baseline: python -m pip list > data/logs/pip-baseline.txt (record only, install nothing globally).
2. Create .venv inside the project root using the approved plain-Python interpreter (never a Conda environment).
3. Activate it in this shell only and confirm which python points inside .venv.
4. Create requirements.txt and requirements-dev.txt with pinned versions from docs/PHASE_2_SETUP_PLAN.md §3, install them, then freeze to requirements.lock.txt (do not hand-edit the lock file).
5. Create .gitignore: .venv/, data/, __pycache__/, *.pyc, .pytest_cache/, *.db, *.log, .env.
6. Create the minimal package: app/__init__.py, app/main.py, app/config.py, app/api/__init__.py, app/api/health.py, plus __init__.py in core/, services/, repositories/, db/, schemas/, rules/.
7. app/main.py assembles the FastAPI app, documents the run command that binds 127.0.0.1 (never 0.0.0.0), and serves static files from frontend/.
8. GET /api/v1/health returns exactly {status, version, database} per API_CONTRACT.md §3.1; database reports SQLite openability (a SELECT 1 is enough here).
9. Add one API test for health.
10. Prove the global interpreter is unchanged: run pip list again with the global interpreter and diff against the baseline; the diff must be empty.
11. Document the exact launch command in README.md §6.

ACCEPTANCE GATE — all must pass with evidence:
[ ] python -m pytest → at least 1 test passes, 0 failures.
[ ] The server starts on 127.0.0.1 and GET /api/v1/health matches the documented shape.
[ ] The global pip list diff before/after is empty.
[ ] No analysis, rewrite, or database-schema code exists yet.

OUT OF BOUNDS: any text-processing logic, migrations, frontend styling, extra dependencies, git init or commits without approval.

RULES: one build step only — never start build step 2. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; no fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: record the commands, versions, results and any deviation in DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail. Then STOP and wait for human approval. Do not start build step 2.
```

---

### BLOCK 2 — Build step 2: Backend foundation (project phase 2)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, ARCHITECTURE.md §2, §7, §8, API_CONTRACT.md §1–§2 and §3.10, SECURITY_PRIVACY.md §4.1, §4.2, §4.5, REQUIREMENTS.md (NFR-001/002/005/011), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 2, "Backend foundation" (project phase 2). API plumbing only: no analysis logic, no tables, no UI.
1. app/config.py: one place for host, port, max_words, max_chars, chunk_words, long_sentence_words, repetition_window, debounce_ms, request_timeout_s, db_path, log_dir — with the documented defaults (docs/PHASE_2_SETUP_PLAN.md §4). No secrets.
2. app/schemas/: request/response models for the documented error shape and health; text-input models with emptiness and length validation.
3. Error handling: one handler mapping exceptions to {error: {code, message, details}}, using the codes in API_CONTRACT.md §2 including 403 FORBIDDEN and 504 TIMEOUT. 500 messages never echo user text.
4. Middleware: reject non-JSON bodies on state-changing routes (multipart import is the only exception), validate Host and Origin against loopback and return 403 on failure, and set the CSP header from SECURITY_PRIVACY.md §4.1.
5. Logging: timestamp, endpoint, status, duration, error code, text length — never text, titles or protected terms. Local file, size-limited.
6. Wire routers under the /api/v1 prefix; keep app/main.py assembly-only.
7. Tests: error shape for 400/403/413/422/500/504, Host/Origin rejection, validator limits (empty text, over-limit text), and health still green.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Every error code in the contract is producible and tested.
[ ] A foreign Origin or Host request is rejected with 403.
[ ] A log file produced by a test run contains no sample text (marker-string check).
[ ] No business logic in routers; no SQL anywhere yet.

OUT OF BOUNDS: implementing analysis endpoints, creating tables, UI work, new dependencies.

RULES: one build step only — never start build step 3. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; no fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail and the exact test commands and counts. Then STOP and wait for human approval. Do not start build step 3.
```

---

### BLOCK 3 — Build step 3: Text processing core (project phase 3)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, ARCHITECTURE.md §3, REQUIREMENTS.md §2.2, TESTING_STRATEGY.md §5.4, §5.5, §7, PERFORMANCE_REQUIREMENTS.md §4, API_CONTRACT.md §3.2, DECISIONS.md (DEC-021), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 3, "Text processing core" (project phase 3). Analysis only: no rewriting, no grammar rules, no UI, no database.
1. app/core/tokenizer.py: sentence and word segmentation with code-point offsets; handle abbreviations (Dr., e.g., U.S.), decimals, quotes, ellipses, CRLF, tabs, Unicode.
2. app/core/statistics.py: characters, words, sentences, paragraphs, average words per sentence.
3. app/core/readability.py: Flesch Reading Ease and Flesch-Kincaid Grade with an explicit syllable estimator and a method_note.
4. app/core/repetition.py: adjacent repeated words, repeated words within the configured window excluding stop words, repeated sentence openings.
5. app/core/structure.py: long sentences above the configured word count and run-on candidates.
6. app/core/protected.py: protected spans (numbers, dates, URLs, emails, quoted text, code spans, CamelCase/ALL-CAPS heuristics, user terms) — needed now so analysis and later rewriting share one implementation.
7. app/core/offsets.py: offset validation and the 0-based, end-exclusive code-point convention (DEC-021).
8. app/core/registry.py: rule registry; a raising rule is skipped and listed in skipped_rules (NFR-005), never fatal.
9. Service plus endpoint: POST /api/v1/analyze returning the exact contract shape including processing_ms, with paragraph-aligned chunking above the chunk threshold and offsets mapped back to the full document.
10. Tests: unit tests per module, readability known-answer tests computed by hand, the edge-case suite from TESTING_STRATEGY.md §7, a chunk-boundary test proving no sentence is split, and a rule-failure isolation test.
11. Benchmark script in benchmarks/ at 100 / 1,000 / 5,000 / 20,000 / 50,000 words; record measured numbers.

ACCEPTANCE GATE — all must pass with evidence:
[ ] All analyzer tests pass; readability values match the hand calculations within the documented tolerance.
[ ] No I/O import (sqlite3, requests, pathlib writes) appears anywhere in app/core/.
[ ] Offsets verified against an emoji and accent case, with the same conversion the frontend will use.
[ ] Chunking never splits a sentence and offsets stay valid for the whole document.
[ ] A baseline benchmark is recorded, with targets and measurements clearly separated.

OUT OF BOUNDS: rewriting, grammar rules, frontend, database, ML/NLP libraries.

RULES: one build step only — never start build step 4. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; never present a target as a measured result. No fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md and PERFORMANCE_REQUIREMENTS.md §9 if you measured, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the measured numbers, and honest limits of the tokenizer and readability estimates. Then STOP and wait for human approval. Do not start build step 4.
```

---

### BLOCK 4 — Build step 4: Rule-based rewriter (project phase 4)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, ARCHITECTURE.md §3, REQUIREMENTS.md §2.4 and §4, TESTING_STRATEGY.md §5.2, §5.6, §5.7, §5.8, API_CONTRACT.md §3.3–§3.5, DECISIONS.md (DEC-009), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 4, "Rule-based rewriter" (project phase 4). Suggestions only, strictly conservative, never guessing.
1. app/rules/rewrite_rules.py: safe transformations only — wordy-phrase shortening from a curated list, splitting overlong sentences at safe conjunctions, varying repeated sentence openings only when it is safe.
2. app/core/rewriter.py: apply rules, drop any suggestion intersecting a protected span (from app/core/protected.py), drop overlaps keeping the higher confidence, and attach confidence, meaning_risk and warnings to each suggestion.
3. app/core/safety_checks.py: implement the six triggers in TESTING_STRATEGY.md §5.6 (numbers/dates/names moved, negation changed, quantifier or modal changed, logical conjunction swapped, split/merge pronoun risk, low confidence).
4. app/core/diff.py: word-level diff for POST /api/v1/compare.
5. Services and endpoints: POST /api/v1/rewrite, POST /api/v1/rewrite/apply (apply end-to-start, skip stale mismatched suggestions), POST /api/v1/compare.
6. Regression fixtures: 30 synthetic passages in tests/fixtures/regression/ with reviewed expected suggestions, including names, numbers, dates, quotations, technical terms, code and URLs.
7. Tests: every rule positive, negative and edge case; the protected-token suite must be 100%; applying zero suggestions returns a byte-identical original; a stale suggestion is skipped; overlapping suggestions are never returned.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Protected-token regression is 100% (number multiset, dates, names, URLs, quoted text, technical terms).
[ ] A sentence with a protected span inside the rewrite window is left unchanged.
[ ] Every meaning_risk trigger has a test proving the warning appears.
[ ] Zero accepted suggestions produces output identical to the input.
[ ] No rule changes negation count, modals or quantifiers.

OUT OF BOUNDS: grammar/vocabulary/tone rules (build step 5), UI work, persistence.

RULES: one build step only — never start build step 5. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; never claim perfect meaning preservation — report only what the checks actually detected. No fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the pass rates you actually measured, and the cases where the rewriter deliberately returned "leave unchanged". Then STOP and wait for human approval. Do not start build step 5.
```

---

### BLOCK 5 — Build step 5: Grammar and vocabulary (project phase 5)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, REQUIREMENTS.md §2.3, docs/OPEN_QUESTIONS.md §3, TESTING_STRATEGY.md §5.3, API_CONTRACT.md §3.2 and §3.11, DECISIONS.md (DEC-015), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 5, "Grammar and vocabulary" (project phase 5). Practical, explainable checks with honestly documented limits.
1. Implement the 10 grammar rules listed in docs/OPEN_QUESTIONS.md §3 as isolated modules in app/core/grammar/, registered by rule_id, each returning a finding, a fix and a one-sentence plain-English explanation.
2. app/core/vocabulary.py plus app/rules/vocabulary.py: a curated offline list of about 150 entries with short notes. No external dictionary, no download.
3. Passive-voice candidate detection and overused/vague word flags, always labelled "possible".
4. Tone rules for the formal and neutral/plain modes via documented lists (contraction expansion, informal phrase replacement) in app/core/tone.py.
5. Extend POST /api/v1/analyze with grammar, vocabulary and style findings; add GET /api/v1/vocabulary/{word}.
6. Document explicitly what is not detected (FR-023) — in the UI limits text and in each module docstring.
7. Measure per-rule precision and recall on the regression dataset and record the real numbers. Downgrade to "possible" or disable by default any rule with a high false-positive rate.
8. Tests per rule: positive, negative, edge cases, and presence of an explanation.

ACCEPTANCE GATE — all must pass with evidence:
[ ] All 10 rules implemented, individually testable and individually disable-able.
[ ] Every finding has a location, a severity and a one-sentence explanation.
[ ] Precision and recall measured and recorded — no invented numbers.
[ ] The limits list is published in the app and in the documents.
[ ] Vocabulary lookups work fully offline and return an empty result rather than guessing.

OUT OF BOUNDS: new dependencies, ML libraries, larger lexicons, external dictionaries, spelling correction beyond the curated list.

RULES: one build step only — never start build step 6. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; never inflate a coverage number. No fake or stubbed functionality; never delete user data. No user text in logs. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md with the measurement table, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail and an honest list of what these rules still miss. Then STOP and wait for human approval. Do not start build step 6.
```

---

### BLOCK 6 — Build step 6: Frontend and design (project phase 6)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, DESIGN_SYSTEM.md (all of it), API_CONTRACT.md §1 and §3.6, SECURITY_PRIVACY.md §4.3, REQUIREMENTS.md §2.5–§2.7, DECISIONS.md (DEC-018, DEC-021), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 6, "Frontend and design" (project phase 6). The real UI, built strictly from the approved design system, with no fake controls.
1. frontend/css/tokens.css (exact tokens), base.css (reset, typography, layout), components.css (buttons, cards, badges, tabs, modal, toast, diff).
2. frontend/index.html: header, editor pane, side panel with Analysis / Suggestions / Vocabulary tabs, status bar with counts, readability, analysis state and save state, plus the static "Offline · running locally" pill (FR-058). Screens: Editor, Comparison, Documents, Settings, About (including the integrity notice).
3. frontend/js/api.js: fetch wrapper that maps JSON errors to friendly messages, supports abort, and does not retry in a way that hammers the server.
4. frontend/js/editor.js: textarea with 600 ms debounced analysis, cancellation of superseded requests, undo/redo with at least 50 steps (FR-057), and busy states that never block typing (FR-060).
5. frontend/js/analysis-panel.js: findings with type, severity and explanation; keyboard reachable; aria-live status.
6. frontend/js/compare-view.js: side-by-side original and suggested text, per-suggestion Accept/Reject, accept-all and reject-all with confirmation, meaning-risk badges, and diff rendering using textContent only.
7. frontend/js/utils.js: code-point to UTF-16 offset conversion (DEC-021), escaping and formatting helpers.
8. Responsive down to 768 px; visible focus; contrast verified with a checker and the ratios recorded; prefers-reduced-motion respected.
9. No external fonts, icons, scripts or images — local assets only. No dead buttons: any control that is not implemented is absent, not fake.
10. Run the manual checklist and record it.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Design tokens match the document exactly; no framework, no CDN, no build step.
[ ] Every visible control does something real.
[ ] The main flow can be completed keyboard-only.
[ ] Contrast ratios measured and recorded; no status conveyed by color alone.
[ ] User text rendered only via textContent; no innerHTML with user data.
[ ] Manual checklist complete, listing what was not tested.

OUT OF BOUNDS: changing tokens or layout without approval, adding a framework, persistence work (build step 7).

RULES: one build step only — never start build step 7. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done. No fake or stubbed functionality; never delete user data. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md with the checklist result, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail. Say plainly which screens you could not verify. Then STOP and wait for human approval. Do not start build step 7.
```

---

### BLOCK 7 — Build step 7: Database and document management (project phase 7)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, DATABASE_SCHEMA.md (all of it), API_CONTRACT.md §3.7–§3.9, SECURITY_PRIVACY.md §4.4, REQUIREMENTS.md §2.1 and §2.7, DECISIONS.md (DEC-023, DEC-027, DEC-029), docs/OPEN_QUESTIONS.md (OQ-6), DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 7, "Database and document management" (project phase 7). Durable, append-only storage with history, backup and TXT/DOCX handling.
1. app/db/connection.py: sqlite3 connection factory with PRAGMA foreign_keys = ON, WAL, short transactions and parameterized helpers.
2. app/db/migrations/0001_initial.sql: the tables and indexes exactly as documented (no analysis_runs table unless benchmarks justify it).
3. app/db/migrate.py: numbered, ordered, transactional migrations tracked in schema_migrations, with an automatic backup before applying.
4. app/repositories/documents_repository.py, versions_repository.py, settings_repository.py, protected_terms_repository.py: all SQL lives here; list queries never select full content; creation order is document (current_version_id NULL) → version 1 → update current_version_id (DEC-023).
5. Services and endpoints: create, list, open, rename, delete (confirmation required), version list and get, restore (appends a new version with source='restore', DEC-029 — never rewinds history), settings, protected terms, backup (SQLite backup API into data/backups/, FR-056), and erase-all requiring confirm: "DELETE".
6. Import and export: TXT must work. DOCX only if approved (DEC-014 / OQ-6): python-docx, max 5 MB, text only, formatting loss stated. Never use a client-supplied file name as a path.
7. Frontend frontend/js/documents.js: list with word counts from the current version, open, save, history panel, restore with confirmation, delete with confirmation, backup button, and search if FR-055 is built.
8. Tests: migration on an empty and a seeded database, rollback on failure, persistence across restart, optimistic conflict (409), restore append-only behaviour, backup integrity (PRAGMA integrity_check), delete cascade, erase-all leaving backups intact, import size and type rejection.
9. Record EXPLAIN QUERY PLAN output for the list and history queries.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Schema matches the document; every change has a migration and a decision entry.
[ ] The original text is byte-identical after any number of saves.
[ ] Persistence across restart verified.
[ ] Restore creates a new version and deletes nothing.
[ ] The backup file opens cleanly and passes integrity_check.
[ ] No SQL outside app/repositories/ and app/db/.

OUT OF BOUNDS: schema drift, new tables without approval, full-text search index, changing the version model.

RULES: one build step only — never start build step 8. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done; never delete user data, the database file or backups. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the query plans you recorded, and any data-safety limitation you found. Then STOP and wait for human approval. Do not start build step 8.
```

---

### BLOCK 8 — Build step 8: Integration (project phases 6 + 7)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, ARCHITECTURE.md §4, API_CONTRACT.md (all), DESIGN_SYSTEM.md §5, REQUIREMENTS.md §2.5, DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 8, "Integration". The whole product must work end to end, with no orphaned UI and no duplicate requests.
1. Wire every implemented feature to its endpoint and remove any remaining stub or unused code path.
2. Loading and busy indicators for analyze, rewrite, compare, save and backup; cancellation of superseded analysis.
3. Friendly messages for every error code (400/403/404/409/413/422/500/503/504), including "your text has not been changed" where that is true.
4. Debounce and abort so typing never queues requests; no polling.
5. Guarantee the full flow: type → analyze → suggest → compare → accept or reject → apply → save version → history → restore → export.
6. Record a manual end-to-end walkthrough, including a document with names, numbers, dates and code.
7. Update README.md with run and setup instructions plus a short user flow.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Every MUST requirement is either visibly working or reported as not done — never implied.
[ ] No console errors and no CSP violations during the walkthrough.
[ ] The browser Network tab shows only 127.0.0.1 requests.
[ ] Typing large text does not produce a request storm.

OUT OF BOUNDS: new features not in REQUIREMENTS.md, redesigning the UI to hide gaps, changing the API contract.

RULES: one build step only — never start build step 9. Inspect files before editing. List the files you will create or modify before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done. No fake or stubbed functionality; never delete user data. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the walkthrough record, and the requirements that still do not work. Then STOP and wait for human approval. Do not start build step 9.
```

---

### BLOCK 9 — Build step 9: Testing and quality assurance (project phase 8)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, TESTING_STRATEGY.md (all of it), SECURITY_PRIVACY.md §8, PERFORMANCE_REQUIREMENTS.md §8, API_CONTRACT.md §2, DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 9, "Testing and quality assurance" (project phase 8). Evidence, not assertions.
1. Run the full pytest suite and fix causes, not tests.
2. Integration and workflow tests: analyze → rewrite → apply → save → restore.
3. Run the regression dataset; the protected-token suite must be 100%.
4. Security checks: Host/Origin rejection, XSS payload rendering, size limits, malformed import, SQL injection attempt, and the no-text-in-logs marker test.
5. Offline test: disable the network adapters, run the full feature checklist and the suite, confirm no outbound attempts.
6. Large-document test at 50,000 words: completion, offsets, UI responsiveness, and graceful failure above the limit.
7. Fill in the requirement traceability table (TESTING_STRATEGY.md §11) with test IDs and the last result.
8. Update DEVELOPMENT_PROGRESS.md with commands, counts and known failures.

ACCEPTANCE GATE — all must pass with evidence:
[ ] The full suite passes locally; any failure is reported, not hidden.
[ ] Every MUST requirement maps to a passing test, or is explicitly reported as unmet.
[ ] The offline checklist is complete with evidence.
[ ] No user text appears in logs; no external URL appears anywhere in the source.
[ ] The meaning-preservation suite is green on all 30 fixtures.

OUT OF BOUNDS: deleting or skipping failing tests, loosening assertions, adding a test framework, changing thresholds to make a test pass.

RULES: one build step only — never start build step 10. Inspect files before editing. No dependency, schema, API, architecture or design change without human approval. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim a passing suite you did not run; report commands and counts exactly. Never delete user data. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md and the traceability table, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the exact commands, the pass/fail counts, and the unmet requirements listed plainly. Then STOP and wait for human approval. Do not start build step 10.
```

---

### BLOCK 10 — Build step 10: Performance optimization (project phase 8)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, PERFORMANCE_REQUIREMENTS.md (all of it), ARCHITECTURE.md §6, DEVELOPMENT_PROGRESS.md, benchmarks/.

YOUR TASK — Build step 10, "Performance optimization" (project phase 8). Meet or honestly report the proposed targets on this machine.
1. Measure startup (cold), analyze at 200 / 1,000 / 5,000 / 50,000 words, rewrite at 1,000, compare at 1,000, saving a 10,000-word version, and listing 1,000 documents.
2. Measure process memory idle, during a 1,000-word and a 50,000-word analysis, and after 100 analyses as a leak check.
3. Profile before optimizing; optimize only the measured hot spot.
4. Record every result in PERFORMANCE_REQUIREMENTS.md §9 with CPU, RAM, Python version, input size and run count; mark each target met or unmet.
5. If a target is missed, document the measured value and the options; never invent a pass.

ACCEPTANCE GATE — all must pass with evidence:
[ ] Every PT-* and PM-* row is either measured or explicitly marked "not measured".
[ ] Memory stays within a sane bound on 8 GB with a browser running.
[ ] No optimization is accepted without a before/after measurement.
[ ] Results are reproducible with the committed benchmark scripts.

OUT OF BOUNDS: premature micro-optimization, adding caching without evidence, new profiling dependencies without approval, changing output behaviour to gain speed.

RULES: one build step only — never start build step 11. Inspect files before editing. List the files you will change before significant work. No dependency, schema, API, architecture or design change without human approval. Tests come with the code; fix causes, never tests. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim a speedup without a measurement. No fake or stubbed functionality. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update PERFORMANCE_REQUIREMENTS.md §9 and DEVELOPMENT_PROGRESS.md, then output the report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, a targets-vs-measured table, and the deviations you could not close. Then STOP and wait for human approval. Do not start build step 11.
```

---

### BLOCK 11 — Build step 11: Release and college demonstration (project phase 9)

```text
You are the implementation assistant for WriteNatural, a local offline-first English writing assistant for one user on one Windows 11 machine (8 GB RAM). English only. No network at runtime, no LLM, no cloud, no Docker, no microservices, no frontend framework, no ORM. Stack: Python 3.13 inside a project-local .venv; FastAPI + Uvicorn bound to 127.0.0.1; SQLite through stdlib sqlite3 with raw SQL kept inside repositories; vanilla HTML/CSS/JS with no build step; pytest.

Project root: C:/Users/dhanu/OneDrive/Documents/College/Project/WN  (Git Bash: /c/Users/dhanu/OneDrive/Documents/College/Project/WN). Work only inside this folder. Do not touch the parent folders, the parent git repository, global Python, or Conda.

READ FIRST: README.md, PROJECT_RULES.md, PROJECT_CHARTER.md §6–§7, SECURITY_PRIVACY.md §8, TESTING_STRATEGY.md §12, DEVELOPMENT_PROGRESS.md.

YOUR TASK — Build step 11, "Release and college demonstration" (project phase 9). A stable, documented, demo-ready build.
1. Clean-room install following README.md only; fix every gap you find.
2. User documentation: how to start, analyze, review, save, view history, backup and restore, and the known limits.
3. Developer documentation: architecture recap, module map, how to add a rule, how to run tests and benchmarks.
4. Sample documents and 3 demo scenarios (grammar-heavy, verbose/wordy, technical with protected terms), each with expected outcomes.
5. Verify offline startup, clean shutdown, no orphan processes, and that data/ is excluded from version control.
6. Release notes listing features and limitations honestly; tag the version only if Git is approved and the human asks.
7. Final report; human sign-off.

ACCEPTANCE GATE — all must pass with evidence:
[ ] A fresh install works from the documentation alone.
[ ] The demo runs entirely offline.
[ ] All checklists (privacy, accessibility, offline, definition of done) are complete.
[ ] Limitations are stated plainly in the UI and in the release notes.
[ ] No unapproved dependency, schema change or architecture drift.

OUT OF BOUNDS: git push, publishing, deploying, installing anything system-wide, adding features to make the demo look better.

RULES: one build step only. Inspect files before editing. No dependency, schema, API, architecture or design change without human approval. No global installs, nothing outside the project root, no git push, no deploy, no destructive git. Never claim untested work is done. No fake or stubbed functionality; never delete user data. Update DEVELOPMENT_PROGRESS.md and DECISIONS.md when a decision is made.

FINISH: update DEVELOPMENT_PROGRESS.md, then output the final report from AI_WORKFLOW.md §6 with the gate checklist marked pass/fail, the demo script, and the complete honest limitations list. Then STOP for human sign-off.
```

---

## 5. The twenty absolute rules (enforced by every block)

Violating any of these invalidates the work.

1. Complete **one step at a time**.
2. **Never** jump ahead to a later step without approval.
3. **Before starting a step**, read all relevant documentation.
4. **Before editing**, inspect the existing files.
5. **Before significant changes**, list the proposed file modifications.
6. **Never** overwrite working code without reviewing the impact (callers, tests, consumers).
7. **Never** change the approved architecture without explicit approval.
8. **Never** change approved design specifications without approval.
9. **Never** modify the database schema without documenting the change, adding a migration, and getting approval.
10. **Never** add an unnecessary dependency; every dependency needs a decision-log entry and approval.
11. **Never** install packages globally (no global pip, no Conda changes, no PATH edits).
12. **Never** modify files or projects outside the WriteNatural project root.
13. **Never** claim an untested feature is complete.
14. **Never** use fake data or stubbed responses as if they were real functionality.
15. **Never** delete user documents or data without explicit confirmation.
16. **Preserve** existing working functionality.
17. **Run** the relevant tests after each implementation step.
18. **Update** `DEVELOPMENT_PROGRESS.md` after every completed step.
19. **Update** `DECISIONS.md` when an approved technical decision changes.
20. **Provide** a detailed step completion report (`AI_WORKFLOW.md` §6).

Additional prohibitions: no network calls at runtime; no telemetry; no `innerHTML` with user text; no `eval`; no building SQL with string concatenation; no logging user text; no secrets in the repository; no `git push`, deploy, or destructive git operations; no deleting backups or the database file.

---

## 6. If a block has to be shortened

Trim the task list if you must, but **never remove** these parts of a block:

- the CONTEXT paragraph (project, stack, project root, the "no network / no LLM / no cloud" constraints);
- the READ FIRST list;
- the ACCEPTANCE GATE;
- the RULES paragraph;
- the FINISH paragraph ("update `DEVELOPMENT_PROGRESS.md`, report, then STOP").

Those five are the mechanism that keeps an assistant from drifting, claiming untested work, or continuing into the next step on its own.

**Start with BLOCK 0.** It writes no code — it verifies the workspace and answers the blocking questions before anything is installed.
