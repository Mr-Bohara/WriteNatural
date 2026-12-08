# FOLDER STRUCTURE

Status: **Directories created; build steps 1–3 code exists.** The directory skeleton below exists on disk. Empty directories hold a `.gitkeep` placeholder so the structure survives version control. Files marked ✅ exist now; files marked 🕒 are created in the stated phase and do not exist yet. The analyzer files exist because build step 3 is implemented; rewriting, frontend, and database code do not.

Legend: ✅ exists now · 🕒 planned (phase in brackets)

## 1. Planned tree

```
WN/  (project root — see §4)
├── README.md                      ✅
├── PROJECT_CHARTER.md             ✅
├── PROJECT_RULES.md               ✅
├── REQUIREMENTS.md                ✅
├── ARCHITECTURE.md                ✅
├── FOLDER_STRUCTURE.md            ✅
├── DESIGN_SYSTEM.md               ✅
├── API_CONTRACT.md                ✅
├── DATABASE_SCHEMA.md             ✅
├── PERFORMANCE_REQUIREMENTS.md    ✅
├── SECURITY_PRIVACY.md            ✅
├── TESTING_STRATEGY.md            ✅
├── AI_WORKFLOW.md                 ✅
├── MASTER_BUILD_PROMPT.md         ✅
├── DEVELOPMENT_PROGRESS.md        ✅
├── DECISIONS.md                   ✅
├── docs/                          ✅
│   ├── GLOSSARY.md                ✅
│   ├── OPEN_QUESTIONS.md          ✅
│   └── PHASE_2_SETUP_PLAN.md      ✅
│
├── requirements.txt               ✅ [2]  pinned runtime dependencies
├── requirements-dev.txt           ✅ [2]  test/dev dependencies
├── requirements.lock.txt          ✅ [2]  generated freeze (record only)
├── .gitignore                     ✅ [2]
├── .venv/                         ✅ [2]  project virtual environment (never committed)
├── run.bat                        🕒 [2]  simple Windows launcher (OD-10, not approved)
│
├── app/                           ✅ directory
│   ├── main.py                    ✅ [2]  creates the FastAPI app, mounts static files
│   ├── config.py                  ✅ [2]  settings and thresholds
│   ├── api/                       ✅ [2]  routers: health, analyze (exist); rewrite, documents, settings planned
│   ├── services/                  ✅ [3]  analysis_service.py exists; rewrite services planned
│   ├── core/                      ✅ [3]  offsets, tokenizer, findings, statistics, readability,
│   │                                  repetition, structure, protected, registry exist;
│   │                                  grammar, vocabulary, tone, rewriter, diff,
│   │                                  safety_checks planned for later phases
│   ├── rules/                     ✅ [4]  rule definitions and data lists (grammar, wordy phrases)
│   ├── repositories/              ✅ [7]  SQLite access only
│   ├── db/                        ✅ [7]  connection helper
│   │   ├── connection.py          ✅ [2]  connect() and is_available() for the health check
│   │   └── migrations/            ✅       0001_initial.sql, then additive numbered files (none yet)
│   └── schemas/                   ✅ [2]  request/response models
│       ├── health.py              ✅ [2]  HealthResponse
│       ├── text.py                ✅ [2]  shared text validation
│       ├── errors.py              ✅ [2]  error envelope
│       └── analysis.py            ✅ [3]  analyze request/response models
│
├── frontend/                      ✅ [6] served as static files
│   ├── index.html                 🕒
│   ├── css/                       ✅ tokens.css, base.css, components.css
│   ├── js/                        ✅ api.js, editor.js, analysis-panel.js, compare-view.js,
│   │                              documents.js, settings.js, utils.js
│   └── assets/                    ✅ local icons only (no CDN)
│
├── data/                          ✅ runtime data (never committed)
│   ├── writenatural.db            🕒 SQLite file
│   ├── logs/                      ✅ local logs without user text
│   └── backups/                   🕒 [7] timestamped database copies (DEC-027)
│
├── tests/                         ✅ pytest
│   ├── unit/                      ✅ per engine and rule
│   ├── api/                       ✅ endpoint tests (test_health.py exists)
│   ├── regression/                ✅ fixed sample dataset runner
│   └── fixtures/                  ✅ sample texts and expected outputs (committed)
│       └── regression/            ✅ 30 synthetic passages, added in [4]
│
└── benchmarks/                    ✅ [3,8] benchmark_analysis.py, RESULTS.md, results_baseline.json
```

## 2. Rules for the structure

1. Follow this layout. Changing it needs human approval (PROJECT_RULES.md rule 1) and an update to this file.
2. `core/` contains no I/O (no database, network, or file access).
3. Only `repositories/` and `db/` contain SQL.
4. `rules/` holds data and rule definitions; list changes (for example wordy phrases) are data changes and do not require code changes in `core/`.
5. `data/`, `.venv/`, logs, and user databases are never committed to version control.
6. Test fixtures that contain sample text must be synthetic or properly licensed, never a user's private documents.
7. One module has one responsibility. If a file grows beyond about 400 lines, propose a split.
8. Empty directories hold a `.gitkeep` placeholder; never add code to a directory before its phase is approved.
9. `data/backups/` holds timestamped copies created by FR-056; backups may contain the same private text as the database and are never committed.

## 3. Naming conventions

| Item | Convention | Example |
|---|---|---|
| Python modules | `snake_case.py` | `safety_checks.py` |
| Python classes | `PascalCase` | `RepetitionFinding` |
| JS files | `kebab-case.js` | `compare-view.js` |
| CSS classes | `kebab-case` | `.suggestion-card` |
| Test files | `test_<module>.py` | `test_tokenizer.py` |
| API paths | lowercase, plural nouns, `/api/v1` prefix | `/api/v1/documents` |
| Database tables | `snake_case`, plural | `document_versions` |

## 4. Location of the project

The project root is the current working directory: `C:\Users\dhanu\OneDrive\Documents\College\Project\WN` (recorded 2026-12-07). Earlier drafts named the root `WriteNatural/`; the documents now say "project root" so a rename (OQ-2) cannot create inconsistency. Because the path contains spaces and lives under OneDrive, two cautions apply: keep the virtual environment and database inside the project root, and confirm OneDrive sync does not lock `data/` while the server runs (checked in Phase 2).

There is no project-local Git repository yet (OQ-7). The parent folder is a separate repository and **must not** be used for this project's files.
