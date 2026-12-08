# WriteNatural

> **Status: Phase 3 build step 3 (text processing core) implemented and verified on 2026-12-08, awaiting gate approval. Build steps 1–2 are complete.** The application now has the FastAPI shell, configuration, health endpoint, analysis core, and `POST /api/v1/analyze`. There is no rewriting, grammar, frontend, or database-schema code yet.
>
> The documentation set was audited and corrected on 2026-12-07; every change is recorded in `DECISIONS.md` §2 and `DEVELOPMENT_PROGRESS.md` §7.

WriteNatural is a planned **offline-first writing improvement application**. A user pastes or opens English text, sees an analysis of it, receives suggested improvements, and reviews each suggestion in a before-and-after comparison before accepting or rejecting it.

It is a legitimate writing assistance tool. It is **not** an AI-detector bypass tool, and the project will never claim or promise that text will be "undetectable" (see `PROJECT_CHARTER.md`, section 5).

---

## 1. What WriteNatural will do (planned, not yet built)

| Capability | Short description |
|---|---|
| Grammar improvement | Rule-based detection of common grammar and punctuation problems |
| Readability improvement | Readability scores and flags for long or dense sentences |
| Sentence structure | Detect run-ons, very long sentences, repeated sentence openings |
| Repetition detection | Repeated words, phrases, and sentence starters |
| Vocabulary suggestions | Alternative wording for weak, vague, or overused words |
| Tone adjustment | Limited rule-based shifts (for example formal vs. neutral) |
| Writing analysis | Word, sentence, and paragraph statistics plus quality indicators |
| Meaning-preserving rewriting | Conservative rewrites; leaves text unchanged when unsure |
| Before-and-after comparison | Side-by-side or inline diff with accept/reject per suggestion |

Nothing in this table is implemented. Every capability is a requirement in `REQUIREMENTS.md`.

## 2. Baseline decisions

| Area | Decision |
|---|---|
| Target machine | Windows 11, 8 GB RAM, 512 GB SSD (more than 30 GB free) |
| Backend | Python + FastAPI, served by Uvicorn |
| Frontend | HTML5, CSS3, Vanilla JavaScript (no framework, no build step) |
| Database | SQLite (single local file) |
| Testing | pytest |
| Word files | python-docx, only where needed |
| Text processing (v1) | Lightweight custom rule-based algorithms |
| Architecture | Modular monolith, local browser-based web app |
| Language (v1) | English only |
| Privacy | All data stays on the user's computer; no cloud, no external AI API |
| Local AI model | Optional future feature, only after performance evaluation |

Details and reasoning: `ARCHITECTURE.md` and `DECISIONS.md`.

## 3. Document map

| File | Read it when you need to know... |
|---|---|
| `README.md` | What this project is (this file) |
| `PROJECT_CHARTER.md` | Why the project exists, scope, goals, success criteria, roadmap |
| `PROJECT_RULES.md` | The rules every contributor, human or AI, must follow |
| `REQUIREMENTS.md` | Exactly what the system must do, with IDs |
| `ARCHITECTURE.md` | How the system is structured |
| `FOLDER_STRUCTURE.md` | Where every file should live |
| `DESIGN_SYSTEM.md` | Colors, typography, components, accessibility |
| `API_CONTRACT.md` | Planned HTTP endpoints and data shapes |
| `DATABASE_SCHEMA.md` | Planned SQLite tables, indexes, migrations |
| `PERFORMANCE_REQUIREMENTS.md` | Proposed performance targets and how to measure them |
| `SECURITY_PRIVACY.md` | Privacy promises and security controls |
| `TESTING_STRATEGY.md` | How quality and meaning preservation are verified |
| `AI_WORKFLOW.md` | How multiple AI coding assistants must collaborate |
| `MASTER_BUILD_PROMPT.md` | The step-by-step build instructions an AI assistant executes, phase by phase |
| `DEVELOPMENT_PROGRESS.md` | What has actually been done (the single source of truth for status) |
| `DECISIONS.md` | Log of technical decisions and their status |
| `docs/` | Supporting material: glossary, open questions, Phase 2 setup plan |

## 4. Roadmap summary

1. Phase 1: Project planning and documentation (written; approval pending)
2. Phase 2: Project foundation and environment setup (build steps 1–2 complete)
3. Phase 3: Text analyzer (build step 3 implemented and verified; gate approval pending)
4. Phase 4: Rule-based rewriter (called "humanizer" in the original brief; see `DECISIONS.md` DEC-010)
5. Phase 5: Grammar and vocabulary tools
6. Phase 6: Frontend and dashboard
7. Phase 7: Database integration and document management
8. Phase 8: Testing, optimization, and offline verification
9. Phase 9: College demonstration release

Full roadmap with exit criteria: `PROJECT_CHARTER.md`, section 7.

`MASTER_BUILD_PROMPT.md` describes the same work as **build steps 0–11** (the granularity an AI assistant needs). Its §3 mapping table is the authoritative translation between the two numbering schemes (DEC-019). Neither scheme changes the other's meaning.

## 5. How to get started (for a new contributor or AI assistant)

1. Read this file.
2. Read `PROJECT_RULES.md`.
3. Read `ARCHITECTURE.md`.
4. Read `DEVELOPMENT_PROGRESS.md` to learn what really exists.
5. Read the documents relevant to your task.
6. Follow `AI_WORKFLOW.md`.
7. Execute only the approved phase from `MASTER_BUILD_PROMPT.md`, then stop for approval.

## 6. Running the project

The health and analyze endpoints exist. The interface arrives in build step 6, so `GET /`
currently returns 404 — that is expected, not a fault.

### 6.1 Start the server

From the project root (`C:\Users\dhanu\OneDrive\Documents\College\Project\WN`), in Git Bash:

```bash
source .venv/Scripts/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Or run the project interpreter directly, without activating:

```bash
.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

On Windows `cmd`/PowerShell, replace the activation line with:

```bat
.venv\Scripts\activate
```

Uvicorn prints `Uvicorn running on http://127.0.0.1:8000`. The host must stay `127.0.0.1`;
never use `0.0.0.0` (PROJECT_RULES B9).

### 6.2 Check it responds

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Expected (API_CONTRACT.md §3.1):

```json
{ "status": "ok", "version": "0.1.0", "database": "ok" }
```

`database` is `ok` when the SQLite file at `data/writenatural.db` can be opened and queried.

The analysis endpoint is available too (API_CONTRACT.md §3.2):

```bash
curl -X POST http://127.0.0.1:8000/api/v1/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text":"The the cat sat on the mat. It was very very nice."}'
```

The response contains `statistics`, `readability` (with a `method_note`),
`findings`, `skipped_rules`, and `processing_ms`. Findings use 0-based,
end-exclusive code-point offsets (DEC-021).

### 6.3 Stop it

Press `Ctrl+C` in the terminal running Uvicorn.

The interactive `/docs` and `/redoc` pages are deliberately disabled: FastAPI
builds them from a public CDN, which an offline application must not load, and
the Content Security Policy blocks third-party scripts anyway (DEC-036). The
OpenAPI document itself is served locally at
`http://127.0.0.1:8000/api/v1/openapi.json`.

Every error response uses one shape, `{"error": {"code", "message", "details"}}`
(API_CONTRACT.md §2). A request from a non-loopback host, or a state-changing
request from a foreign origin, returns `403 FORBIDDEN`.

### 6.4 Run the tests

```bash
.venv/Scripts/python.exe -m pytest -q
```

Expected: `149 passed` (1 third-party deprecation warning from FastAPI's own
`TestClient` is expected).

No dependency has ever been installed globally; the full setup history is in
`docs/PHASE_2_SETUP_PLAN.md` and `DEVELOPMENT_PROGRESS.md` §7.

## 7. Honest limitations (documented up front)

- Rule-based rewriting cannot understand meaning. It can only apply safe, pattern-based edits. Where it is unsure, it must leave text unchanged or warn.
- Grammar and tone coverage will be partial and will be measured, not assumed.
- All performance numbers in this repository are **proposed targets** until a measurement is recorded in `PERFORMANCE_REQUIREMENTS.md` section 9.
