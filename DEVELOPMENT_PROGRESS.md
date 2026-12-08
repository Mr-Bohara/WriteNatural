# DEVELOPMENT PROGRESS

**This file is the single source of truth for what actually exists and what has been verified.** Update it after every task. Do not record anything as complete unless it was tested.

Legend: ⬜ Not started · 🟨 In progress · ✅ Complete and verified · ⚠️ Needs attention

## 1. Current status

| Item | Value |
|---|---|
| Current phase | Phase 4: rule-based rewriter (build step 4 implemented and verified; gate report ready for human approval) |
| Phase 1 state | Documents written, audited, and corrected; awaiting human approval (OQ-13) |
| Build step | Build steps 1–2 complete and verified 2026-12-07; build step 3 (text processing core) implemented and verified 2026-12-08; **build step 4 (rule-based rewriter) implemented and verified 2026-12-08, gate report ready for human approval** |
| Application code | Phase-2 shell plus the full phase-3 analyzer and the phase-4 rewriter: `app/core/{offsets,tokenizer,findings,statistics,readability,repetition,structure,protected,registry,safety_checks,rewriter,diff}.py`, `app/rules/rewrite_rules.py`, `app/services/{analysis_service,rewrite_service,compare_service}.py`, `app/schemas/{analysis,rewrite}.py`, `app/api/{analyze,rewrite}.py`. No grammar/vocabulary rules, frontend, database/repositories, or new dependencies. |
| Tests | **438 tests** (`tests/unit/` + `tests/api/` + `tests/regression/`) — `.venv/Scripts/python.exe -m pytest -q` → **438 passed**, 0 failures, 1 third-party deprecation warning; regression dataset: **182 passed** |
| Dependencies installed | Inside `.venv` only: fastapi 0.165.2, uvicorn 0.56.0, pytest 9.2.0, httpx 0.29.0 (+ transitive). Global Python unchanged — verified by empty diff (K-3) |
| Python found on this machine | 3.13.15 plain install at `C:\Users\dhanu\AppData\Local\Programs\Python\Python313`; `.venv` built from it (DEC-031). No Conda present |
| Folder skeleton | Intact; `.gitkeep` placeholders remain only in directories whose phase is not built yet |
| Next phase | Build step 5 (grammar and vocabulary tools) — **do not start without explicit human approval** |
| Last updated | 2026-12-08 |

## 2. Phase tracker

| Phase | Name | Status | Verified by |
|---|---|---|---|
| 1 | Planning and documentation | 🟨 Written and audited, awaiting approval | n/a (documentation) |
| 2 | Foundation and environment setup | ✅ Build steps 1 and 2 complete and verified (gate approval pending) | `python -m pytest` (37 passed), health probe (200), 403 probes, global pip diff (empty) |
| 3 | Text analyzer | 🟨 Implemented and verified 2026-12-08; gate approval pending | `python -m pytest -q` (149 passed), benchmark recorded, no-I/O scan clean |
| 4 | Rule-based rewriter | ✅ Implemented and verified 2026-12-08; gate report ready for approval | `python -m pytest -q` (438 passed), regression dataset (182 passed), protected-token suite 100%, acceptance-gate checklist below |
| 5 | Grammar and vocabulary tools | ⬜ | |
| 6 | Frontend and dashboard | ⬜ | |
| 7 | Database and document management | ⬜ | |
| 8 | Testing, optimization, offline verification | ⬜ | |
| 9 | College demonstration release | ⬜ | |

## 3. Feature tracker

| Req ID | Feature | Status | Tests | Notes |
|---|---|---|---|---|
| FR-010 | Characters, words, sentences, paragraphs, average | ✅ | `tests/unit/test_statistics.py`, `tests/unit/test_tokenizer.py` | Counts are code-point based |
| FR-011 | Flesch Reading Ease and Flesch-Kincaid Grade | ✅ | `tests/unit/test_readability.py` (hand calculations, tolerance 0.1) | Syllables are estimated; `method_note` returned |
| FR-012 | Repeated words in close proximity | ✅ | `tests/unit/test_repetition.py` | Window 20, stop words excluded, min length 3 |
| FR-013 | Repeated sentence openings | ✅ | `tests/unit/test_repetition.py` | Same first two words, three consecutive sentences |
| FR-014 | Long sentences and run-on candidates | ✅ | `tests/unit/test_structure.py` | Long > 30 words; run-on needs ≥ 40 words and ≥ 4 clause markers |
| FR-017 | Findings with type, offsets, severity, explanation | ✅ | `tests/api/test_analyze.py`, `tests/unit/` | Contract shape and offset consistency asserted |
| FR-028 to FR-033 | Rule-based rewrite suggestions (wordy phrases, sentence splits, opening variation) | ✅ | `tests/unit/test_rewrite_rules.py`, `tests/unit/test_rewriter.py`, `tests/api/test_rewrite.py`, `tests/regression/test_regression_dataset.py` | Suggestions with offsets; never overlap; protected sentences left unchanged |
| FR-034 | Apply accepted suggestions to produce revised text | ✅ | `tests/unit/test_rewrite_apply.py`, `tests/api/test_rewrite.py` | End-to-start application; stale/overlap/unknown/out-of-range/duplicate skipped |
| FR-040 | Word-level diff and meaning checks | ✅ | `tests/unit/test_diff.py`, `tests/api/test_compare.py` | difflib on whitespace/non-whitespace tokens; numbers/negations/protected checks |
| FR-044 | Zero accepted suggestions returns byte-identical original | ✅ | `tests/unit/test_rewrite_apply.py`, `tests/regression/test_regression_dataset.py` | `apply_suggestions(text, [], [])` returns `text` unchanged |
| NFR-005 | A failing rule is skipped and reported | ✅ | `tests/unit/test_registry.py` | `skipped_rules` returned; no exception text exposed |
| FR-001 to FR-009, FR-015–FR-060 | Other requirements | ⬜ Not started | None | Later phases; see REQUIREMENTS.md |
| NFR-001 to NFR-012 | Other non-functional requirements | 🟨 Partly covered | `tests/api/test_security.py`, `test_logging.py`, `test_registry.py` | NFR-001's full offline test belongs to build step 9 |

## 4. In progress

Build steps 3 and 4 are both implemented and all their checks pass. The exact next action is **human review of the build step 4 gate report** (and the still-pending build step 3 gate approval). Build step 5 must not begin until the build step 4 gate is approved (MASTER_BUILD_PROMPT.md §2).

## 5. Known issues and limitations

| ID | Issue | Found | Status |
|---|---|---|---|
| K-1 | Approved stack required Python 3.11/3.12, but this machine only has 3.13.15 and 3.14. | 2026-12-07 | **Resolved** — OQ-1 answered; DEC-031 accepts CPython 3.13.15 |
| K-2 | Documentation contradicted disk: build step 1 artifacts existed with no change-log entry, gate report, or approval. | 2026-12-07 | **Resolved** — artifacts inspected, found to match the step 1 specification, and verified (2 tests pass, health 200, lock file matches the real freeze, `pyvenv.cfg` proves the plain interpreter). Recorded in §7. `README.md` and `FOLDER_STRUCTURE.md` corrected |
| K-3 | Build step 1 item 10 requires a recorded global-interpreter proof (`data/logs/pip-after.txt`); the file was missing, so the original claim was unevidenced. | 2026-12-07 | **Resolved** — `pip-after.txt` created with the global interpreter; `diff` against `pip-baseline.txt` is empty |
| K-4 | `.venv/` (~200 MB, thousands of files) and `data/` (live SQLite file) sit inside the OneDrive-synced project folder. OneDrive may sync/lock them mid-write and wastes quota. `data/` write+delete probe passed 2026-12-07. | 2026-12-07 | Open — recommendation: exclude `.venv/` and `data/` from OneDrive sync (needs human approval) |
| K-5 | `fastapi==0.165.2` hard-requires `opentelemetry-api>=1.44.0`, so an OpenTelemetry package appears in `requirements.lock.txt` although no telemetry was approved. Verified harmless: `fastapi/__init__.py` does not import `fastapi.telemetry`, and the OTLP exporter extras are not installed, so no outbound telemetry path exists. | 2026-12-07 | Open — recorded as DEC-033 (proposed); no action taken without approval |
| K-6 | `pytest` emits one third-party `StarletteDeprecationWarning` ("using `httpx` with `starlette.testclient` is deprecated"). It comes from FastAPI's own `testclient.py`, not from project code. | 2026-12-07 | Open — informational; revisit if a later FastAPI/httpx release makes `TestClient` unusable |
| K-7 | No request body-size limit before parsing. | 2026-12-07 | **Resolved 2026-12-08** — `app/middleware.py` rejects a declared `Content-Length` over `settings.max_body_bytes` (4,000,000) with 413 before reading; covered by `tests/api/test_analyze.py` |
| K-8 | A 500 generated by the outermost exception middleware does not carry the CSP header, because the policy middleware never returns a response for it. 500 bodies are JSON, so CSP cannot affect rendering there. | 2026-12-07 | Open — accepted limitation; revisit only if HTML error pages are introduced |
| K-9 | `405 Method Not Allowed` has no code in API_CONTRACT.md, so it is mapped to `400 INVALID_REQUEST`. The status stays 405; only the `code` string is borrowed. | 2026-12-07 | Open — either add a code to the contract or keep the documented mapping |
| K-10 | `POST /analyze` has no 2,000-finding cap. The baseline benchmark returns 9,021 findings for 50,000 synthetic words. PERFORMANCE_REQUIREMENTS §4 asks for a cap with the remainder summarized, but API_CONTRACT §3.2 has no field for the count, so adding one is an unapproved API change (DEC-040, PD-6). | 2026-12-08 | Open — needs human approval for an additive response field |
| K-11 | The tokenizer treats an abbreviation that is not in its list and is followed by a capitalized word as a sentence end (for example an uncommon title). The syllable estimator over-counts some words (`business` → 3). Both limits are documented in the modules and the readability `method_note`. | 2026-12-08 | Accepted limitation; revisit only with evidence from the regression dataset |

## 6. Verified results log

| Date | What was verified | Command / method | Result |
|---|---|---|---|
| 2026-12-07 | Documentation set audited: all 14 existing documents read in full; cross-references, IDs, and counts checked | Manual review + `grep` of references | 28 issues found and corrected; 5 new documents created; no code written |
| 2026-12-07 | Folder skeleton matches `FOLDER_STRUCTURE.md` | `find . -type d` | 23 directories (excluding the project root), 16 `.gitkeep` placeholders, 0 source files |
| 2026-12-07 | Build step 0: workspace contents as documented | `find . -not -path './.venv/*'` | 24 directories incl. root, 16 `.gitkeep`, 19 markdown files, 0 source files, no `.venv` |
| 2026-12-07 | Build step 0: all 18 documents referenced by `MASTER_BUILD_PROMPT.md` §1.5 exist | file-by-file check | 18/18 present |
| 2026-12-07 | Build step 0: `data/` writable under OneDrive (no lock) | wrote and removed `data/.write-probe` | writable and removable |
| 2026-12-07 | Build step 0: port 8000 free | `netstat -ano \| grep :8000` | no listener |
| 2026-12-07 | Build step 0: project path has no spaces or trailing characters | `pwd \| od -c` | `.../College/Project/WN` clean |
| 2026-12-07 | Build step 0: interpreter inventory | `py -0p`, `python --version` | 3.13.15 (default, plain), 3.14.7 (uv), 3.14 (py launcher). **No 3.11/3.12** — blocking, see K-1 |
| 2026-12-07 | Build step 0: machine baseline | `nproc`, `/proc/meminfo`, `df -h` | 12 logical cores, ~7.7 GB RAM total, 54 GB free on C: |
| 2026-12-07 | Build step 0 **re-run**: workspace state | `ls -la`, `find . -type f -not -path './.venv/*'` | 19 markdown files, 16 `.gitkeep`, **but also 20 `.py` files, 3 `requirements*.txt`, `.gitignore`, `.venv/`, `.pytest_cache/`, `data/writenatural.db` (0 bytes)** — contradicts the "no code" claim (K-2) |
| 2026-12-07 | Build step 0 re-run: all 18 §1.5 documents | file-by-file `[ -f ]` loop | 18/18 present |
| 2026-12-07 | Build step 0 re-run: interpreter inventory | `py -0p`, `python --version`, `which -a python` | Active shell resolves to `.venv\Scripts\python.exe` (3.13.15); plain installs at `Python313` (3.13.15) and `pythoncore-3.14-64`; uv 3.14.7; **no Conda** (`env | grep -i conda` empty) |
| 2026-12-07 | Build step 0 re-run: project path bytes | `pwd \| od -c` | ends `W N \n` — no trailing space or stray character |
| 2026-12-07 | Build step 0 re-run: `data/` not locked by OneDrive | write + remove `data/.write-probe` | write OK, delete OK |
| 2026-12-07 | Build step 0 re-run: port 8000 free | `netstat -ano \| grep ':8000 '` | no LISTEN entry before and after the probe |
| 2026-12-07 | Build step 0 re-run: existing code actually works | `.venv/Scripts/python.exe -m pytest -q` | **2 passed**, 1 third-party deprecation warning (Starlette/httpx), 0.85 s |
| 2026-12-07 | Build step 0 re-run: server + health shape | uvicorn on 127.0.0.1:8000, then `curl` | `HTTP 200 {"status":"ok","version":"0.1.0","database":"ok"}`; `GET /` → 404 (no `index.html` yet, as documented in `app/main.py`) |
| 2026-12-07 | Build step 0 re-run: global interpreter untouched | `diff <(global python -m pip list) data/logs/pip-baseline.txt` | **empty diff** (K-3) |
| 2026-12-07 | Build step 1: `.venv` built from the approved plain interpreter | `cat .venv/pyvenv.cfg` | `home`/`executable` = `...\Programs\Python\Python313\python.exe`, `version = 3.13.15`, `include-system-site-packages = false`; no Conda path |
| 2026-12-07 | Build step 1: lock file is a real freeze, not hand-edited | `python -m pip freeze` vs `requirements.lock.txt` | identical (23 packages; only CRLF line endings differ) |
| 2026-12-07 | Build step 1: `.gitignore` has every required entry | `grep -qxF` for `.venv/ data/ __pycache__/ *.pyc .pytest_cache/ *.db *.log .env` | 8/8 present |
| 2026-12-07 | Build step 1 gate: tests | `.venv/Scripts/python.exe -m pytest -q` | **2 passed**, 0 failed, 1 third-party warning, 0.89 s, exit 0 |
| 2026-12-07 | Build step 1 gate: server binds 127.0.0.1 and health shape matches contract | `uvicorn ... --host 127.0.0.1 --port 8000` + `curl /api/v1/health` | `HTTP 200 {"status":"ok","version":"0.1.0","database":"ok"}`; log line `Uvicorn running on http://127.0.0.1:8000`; clean shutdown, no LISTEN socket left |
| 2026-12-07 | Build step 1 gate: global pip diff empty after all work | `diff data/logs/pip-baseline.txt data/logs/pip-after.txt` | **empty** (both 350 bytes) |
| 2026-12-07 | Build step 1 gate: no analysis/rewrite/schema code | `find app -name '*.sql'`, `find app/core app/services app/repositories app/rules -name '*.py' -size +0` | 0 SQL files; only docstring-only `__init__.py` stubs in those packages |
| 2026-12-07 | Build step 2 gate: every contract error code producible and tested | `.venv/Scripts/python.exe -m pytest -q` | **37 passed**, 0 failed, 1.88 s, exit 0. `tests/api/test_error_contract.py` covers 400/403/404/409/413/422/500/503/504 and asserts one identical envelope |
| 2026-12-07 | Build step 2 gate: foreign Host rejected | live `curl -H 'Host: evil.example.com'` | `403 {"error":{"code":"FORBIDDEN",...}}`; loopback and `localhost` accepted |
| 2026-12-07 | Build step 2 gate: foreign Origin rejected | live `curl -X POST -H 'Origin: http://evil.example.com'` | `403 FORBIDDEN`; absent/loopback origin accepted |
| 2026-12-07 | Build step 2 gate: log contains no sample text | `tests/api/test_logging.py` marker-string check + inspection of `data/logs/writenatural.log` | text body marker, empty-text error and 500 exception message all absent; lines hold method/path/status/duration_ms/body_bytes/code only |
| 2026-12-07 | Build step 2 gate: no business logic in routers, no SQL | `grep` for SQL in `app/`, router imports of `services`/`repositories`/`core` | no SQL outside `app/db/`; `app/api/` imports nothing but its schema and the db health check |
| 2026-12-07 | Build step 2: CSP present on real responses | live `curl -i /api/v1/health` | `content-security-policy: default-src 'self'; img-src 'self' data:; ...` matches SECURITY_PRIVACY §4.1 |
| 2026-12-07 | Build step 2: docs disabled, OpenAPI local | live `curl -o /dev/null -w '%{http_code}'` | `/docs` → 404, `/api/v1/openapi.json` → 200 (DEC-036) |
| 2026-12-07 | Build step 2: no outbound network imports | `grep` for `requests`, `httpx`, `socket`, `urllib.request`, `http.client` in `app/` | none |
| 2026-12-08 | Build step 3 gate: full suite | `.venv/Scripts/python.exe -m pytest -q` | **149 passed**, 0 failed, 1 third-party Starlette warning, 1.37 s, exit 0 |
| 2026-12-08 | Build step 3 gate: analyzer unit tests | `.venv/Scripts/python.exe -m pytest tests/unit -q` | **91 passed** |
| 2026-12-08 | Build step 3 gate: analyze endpoint tests | `.venv/Scripts/python.exe -m pytest tests/api/test_analyze.py -q` | **21 passed** (shape, limits, offsets, edge cases) |
| 2026-12-08 | Build step 3 gate: readability matches hand calculations | `tests/unit/test_readability.py` | Two hand-computed examples within 0.1 (FRE 116.145 / FKGL -1.45; FRE 80.1342 / FKGL 3.2094) |
| 2026-12-08 | Build step 3 gate: no I/O imports in core | `grep -rnE "import (sqlite3\|requests\|pathlib\|os\|socket\|urllib\|http\.client)" app/core/` and `grep -rn "open(" app/core/` | no matches |
| 2026-12-08 | Build step 3 gate: emoji and accent offsets | `tests/unit/test_offsets.py`, `tests/api/test_analyze.py::test_emoji_offsets_use_code_points_and_match_the_frontend_conversion` | code-point span (7, 14) in `Café 😀 the the cat.`; UTF-16 (8, 15); round-trip passes |
| 2026-12-08 | Build step 3 gate: chunking never splits a sentence | `tests/unit/test_chunking.py` | every chunk starts at a sentence start and ends at a sentence end; a 100-word sentence stays whole; findings from a 4,000+ word document map to the full text |
| 2026-12-08 | Build step 3 gate: rule failure isolation | `tests/unit/test_registry.py` | raising rule listed in `skipped_rules`; other rules still return findings; invalid spans also skipped |
| 2026-12-08 | Build step 3: baseline benchmark | `.venv/Scripts/python.exe benchmarks/benchmark_analysis.py --json benchmarks/results_baseline.json` | 100/1k/5k core p50 0.7/6.9/48.5 ms; 20k/50k 206.0/513.7 ms; HTTP p95 10.7/36.8/76.0/248.0/623.4 ms; see `benchmarks/RESULTS.md` |
| 2026-12-08 | Build step 4 gate: full suite | `.venv/Scripts/python.exe -m pytest -q` | **438 passed**, 0 failed, 1 third-party Starlette warning, 4.96 s, exit 0 |
| 2026-12-08 | Build step 4 gate: rewrite unit tests | `.venv/Scripts/python.exe -m pytest tests/unit/test_rewrite_rules.py tests/unit/test_safety_checks.py tests/unit/test_rewriter.py tests/unit/test_diff.py tests/unit/test_rewrite_apply.py -q` | **82 passed** |
| 2026-12-08 | Build step 4 gate: rewrite/apply/compare endpoint tests | `.venv/Scripts/python.exe -m pytest tests/api/test_rewrite.py tests/api/test_compare.py -q` | **25 passed** |
| 2026-12-08 | Build step 4 gate: regression dataset (30 cases) | `.venv/Scripts/python.exe -m pytest tests/regression/test_regression_dataset.py -q` | **182 passed** |
| 2026-12-08 | Build step 4 gate: protected-token suite | `tests/regression/test_regression_dataset.py::test_protected_token_suite` | **100%** — numbers multiset, dates, names, URLs, quoted text, technical terms, email, code, camelcase, allcaps all preserved |
| 2026-12-08 | Build step 4 gate: every meaning-risk trigger has a test | `tests/unit/test_safety_checks.py` + `tests/api/test_rewrite.py::test_pronoun_risk_warning_is_visible_through_the_api` | All six triggers (protected_content_changed, protected_content_moved, negation_changed, quantifier_or_modal_changed, conjunction_changed, pronoun_reference_risk, low_confidence) exercised |
| 2026-12-08 | Build step 4 gate: zero accepted suggestions is byte-identical | `tests/unit/test_rewrite_apply.py::test_zero_accepted_suggestions_is_byte_identical`, `tests/regression/test_regression_dataset.py::test_zero_accepted_suggestions_is_byte_identical` | `apply_suggestions(text, [], [])` returns `text` unchanged for every regression case |
| 2026-12-08 | Build step 4 gate: suggestions never overlap and each intersects no protected span | `tests/api/test_rewrite.py::test_suggestions_never_overlap_and_slice_the_text`, regression `test_no_suggestion_intersects_a_protected_span`, `test_suggestions_do_not_overlap` | Verified for all 30 regression cases |
| 2026-12-08 | Build step 4 gate: protected sentences left unchanged | `tests/api/test_rewrite.py::test_protected_sentence_is_left_unchanged`, regression `test_protected_sentence_is_left_unchanged` | Sentence carrying a number/date/quote/URL/email/code/term inside the rewrite window is left unchanged |
| 2026-12-08 | Build step 4: router path fixed (double-prefix bug) | Inspection of `app.openapi()` paths | Routes were registered as `/api/v1/api/v1/rewrite`; router annotations changed to relative paths `/rewrite`, `/rewrite/apply`, `/compare` so the `/api/v1` prefix from `include_router` applies once |

## 7. Change log (append newest at the top)

### 2026-12-08 — Build step 4: rule-based rewriter (suggestions, apply, compare)

**Created:**

| File | Reason |
|---|---|
| `app/rules/rewrite_rules.py` | Curated wordy-phrase list (`WORDY_PHRASES`), sentence-split separators (`SPLIT_SEPARATORS`), trailing-phrase prepositions, `RewriteThresholds`, `RewriteContext`, `RewriteCandidate`, `RegisteredRewriteRule`, `wordy_phrase_candidates`, `split_sentence_candidates`, `repeated_opening_candidates`, `build_default_rewrite_rules` |
| `app/core/safety_checks.py` | Six meaning-risk triggers: `protected_content_changed`, `protected_content_moved`, `negation_changed`, `quantifier_or_modal_changed`, `conjunction_changed`, `pronoun_reference_risk`, `low_confidence`; `Warning` dataclass; `evaluate_suggestion` |
| `app/core/rewriter.py` | `Suggestion`, `UnchangedSentence`, `DroppedSuggestion`, `RewriteResult`; `generate_suggestions` (sentence guard, overlap resolution by confidence, warning attachment, `s_001..` ids); `apply_suggestions` (end-to-start, skip stale/overlap/unknown/out-of-range/duplicate, byte-identical when none applied) |
| `app/core/diff.py` | `word_diff` (difflib.SequenceMatcher on whitespace/non-whitespace tokens), `DiffOp`, `MeaningChecks`, `check_meaning` / `compare_texts`; numbers multiset, negations count, protected-terms preservation |
| `app/services/rewrite_service.py` | `rewrite_text` (timing, config thresholds), `apply_suggestions` use-case, `AcceptedSuggestion` (optional `original`), `ApplyResult` |
| `app/services/compare_service.py` | `compare_documents` → `compare_texts` |
| `app/schemas/rewrite.py` | Pydantic models: `RewriteRequest`/`RewriteOptions` (strength validation, protected-terms validation, extra="allow"), `RewriteResponse`, `SuggestionModel`, `UnchangedSentenceModel`, `ProtectedSpanModel`, `DroppedSuggestionModel`, `ApplyRequest`/`ApplySuggestionModel` (optional `original`), `ApplyResponse`, `CompareRequest`/`CompareResponse`, `MeaningChecksModel` |
| `app/api/rewrite.py` | Router for `POST /api/v1/rewrite`, `POST /api/v1/rewrite/apply`, `POST /api/v1/compare` (relative paths so the `/api/v1` prefix from `include_router` applies once) |
| `tests/unit/test_rewrite_rules.py` | Phrase-list, split, and opening-variation rule tests (positive/negative/edge) |
| `tests/unit/test_safety_checks.py` | All six meaning-risk triggers exercised; negation/modal/quantifier/conjunction counts |
| `tests/unit/test_rewriter.py` | Sentence guard, overlap resolution, confidence ordering, warning attachment, ids, application |
| `tests/unit/test_diff.py` | Word diff reconstruction, meaning checks |
| `tests/unit/test_rewrite_apply.py` | Stale/out-of-range/overlap/unknown/duplicate skipping; zero-accepted byte-identical; applied ids sorted |
| `tests/api/test_rewrite.py` | 20 endpoint tests: contract shape, validation (strength/protected-terms/empty/text), protected sentence, user terms, strength split, pronoun warning, apply, stale, unknown id |
| `tests/api/test_compare.py` | 8 endpoint tests: contract shape, diff reconstruction, meaning checks, number/negation/protected reporting, empty revised, identical texts |
| `tests/regression/test_regression_dataset.py` | 30 parametrized regression cases with reviewed expected suggestions; protected-token suite; zero-accepted identity; no-overlap; no suggestion touches protected; sentence guard; apply-all protected-token survival |
| `tests/fixtures/regression/` | 30 fixture dirs, each with `input.txt` + `expected_suggestions.json` (strength, protected_terms, notes, suggestions, unchanged count) |
| `docs/STEP_4_STATE.md` | Single resume checkpoint |

**Modified:**

| File | Reason |
|---|---|
| `app/main.py` | Includes the rewrite router |
| `app/config.py` | Adds `rewrite_min_clause_words = 8`, `rewrite_max_protected_terms = 200` |
| `app/core/repetition.py` | Adds `sentence_opening_runs` helper (shared with repetition findings; no behavior change) |
| `DECISIONS.md` | DEC-041 (build step 4 thresholds), DEC-042 (warning shape + optional original on apply request), DEC-043 (difflib), DEC-044 (rewrite request/options contract shape) |
| `API_CONTRACT.md` | §1 status line; §3.3–3.5 marked implemented; §3.3 request shape uses `options` dict |
| `FOLDER_STRUCTURE.md` | Marks the phase-4 files that now exist |
| `README.md` | Status, rewrite/apply/compare examples, real test count |
| `DEVELOPMENT_PROGRESS.md` | Statuses, phase/feature trackers, §6 verification rows, §7 this entry, §8 approval-log row |

**Test fixes during the step (causes, not weakened tests):** the rewrite router registered its routes with absolute paths (`/api/v1/rewrite`) while `include_router` in `app/main.py` already prefixes with `/api/v1`, producing double-prefixed paths (`/api/v1/api/v1/rewrite`) and 404s; the router annotations were changed to relative paths (`/rewrite`, `/rewrite/apply`, `/compare`). The schema layer was converted from a broken self-import to Pydantic models that match the contract `options` dict shape, with strength validation, protected-terms validation (empty/whitespace and 200-term cap), and `extra="allow"` so unknown option keys are ignored.

**Not done (by design):** no grammar/vocabulary/tone rules (build step 5), no UI, no persistence, no new dependency, nothing outside the project root.

### 2026-12-08 — Build step 3: text processing core (analysis only)

**Created:**

| File | Reason |
|---|---|
| `app/core/offsets.py` | Single source for DEC-021 span validation and code-point ↔ UTF-16 conversion |
| `app/core/tokenizer.py` | Paragraph, sentence and word segmentation with offsets |
| `app/core/findings.py` | Shared `Finding` shape used by every rule |
| `app/core/statistics.py` | FR-010 counts |
| `app/core/readability.py` | FR-011 scores, explicit syllable estimator, `method_note` |
| `app/core/repetition.py` | FR-012/FR-013 rules with stop-word exclusion |
| `app/core/structure.py` | FR-014 long sentences and run-on candidates |
| `app/core/protected.py` | Protected spans shared with build step 4 |
| `app/core/registry.py` | Rule registry with per-rule failure isolation (NFR-005) |
| `app/services/analysis_service.py` | Analysis use-case, paragraph-aligned chunking, global offset remap, `processing_ms` |
| `app/schemas/analysis.py`, `app/api/analyze.py` | `POST /api/v1/analyze` request/response models and router |
| `tests/unit/test_{offsets,tokenizer,statistics,readability,repetition,structure,protected,registry,chunking}.py` | 91 unit tests including the §7 edge-case checklist |
| `tests/api/test_analyze.py` | 21 endpoint tests: contract shape, validation, size guard, emoji/accent offsets |
| `benchmarks/benchmark_analysis.py`, `benchmarks/RESULTS.md`, `benchmarks/results_baseline.json` | Reproducible measurement at all five sizes and a recorded baseline |
| `docs/STEP_3_STATE.md` | Single resume checkpoint so later sessions edit rather than recreate |

**Modified:**

| File | Reason |
|---|---|
| `app/main.py` | Includes the analyze router |
| `app/config.py` | Adds repeated-opening, run-on and max-body-size thresholds |
| `app/middleware.py` | Declared `Content-Length` guard (K-7) |
| `app/schemas/text.py` | Extracts `validate_text_value`, reused by the analyze request (no duplicate validation) |
| `DECISIONS.md` | DEC-037–DEC-040, PD-6 |
| `PERFORMANCE_REQUIREMENTS.md` | CPU/RAM recorded in §1; measured analysis baseline in §9 |
| `API_CONTRACT.md` | Status line records the implemented analyze endpoint |
| `FOLDER_STRUCTURE.md` | Marks the phase-3 files that now exist |
| `README.md` | Status, analyze example, real test count |
| `DEVELOPMENT_PROGRESS.md` | Statuses, K-7 resolved, K-10/K-11, verification rows, this entry |

**Test fixes during the step (causes, not weakened tests):** the tokenizer merged a sentence that started lowercase after a period, so a single period after a complete word now always ends a sentence; "sat" (weekday) was misread as an abbreviation, so weekday/month abbreviations only count when capitalized; four hand calculations and two offset expectations in my own new tests were wrong and were corrected against the formulas and the actual code-point layout.

**Not done (by design):** no rewriting, diff, safety checks, rewrite endpoints, grammar or vocabulary rules, frontend, database/repositories, migrations, or new dependencies; no build step 4 work; the findings cap is deferred pending approval (K-10).

### 2026-12-07 — Build step 2: backend foundation (API plumbing only)

**Created:**

| File | Reason |
|---|---|
| `app/schemas/errors.py` | One `ErrorBody`/`ErrorDetail` model for the contract error shape |
| `app/errors.py` | Eight typed exceptions, the response builder, and handlers for `AppError`, validation errors, HTTP errors and unexpected exceptions |
| `app/schemas/text.py` | Text input model: empty/whitespace, control-character and 50,000-word / 500,000-character limits with typed errors |
| `app/logging_config.py` | Local rotating log (1 MB × 3) at `data/logs/writenatural.log`; counts only, never text |
| `app/middleware.py` | Loopback `Host` check, `Origin` + JSON-body check on state-changing requests, CSP header, per-request log line |
| `tests/api/conftest.py`, `test_error_contract.py`, `test_security.py`, `test_validators.py`, `test_logging.py` | 35 new tests covering the gates above |

**Modified:**

| File | Reason |
|---|---|
| `app/main.py` | Registers logging, handlers and middleware; includes routers under `/api/v1`; keeps the module assembly-only; `serve_frontend` seam for tests; CDN docs disabled (DEC-036) |
| `tests/api/test_health.py` | Uses a loopback base URL, because the Host policy now rejects the default `testserver` host |
| `README.md` | §6.3 records the disabled docs pages and the error shape |
| `API_CONTRACT.md` | Status line and §4 updated: health exists; docs disabled; pre-routing errors use the §2 shape |
| `SECURITY_PRIVACY.md` | §4.2 control-character policy defined (DEC-035); §10 verification table filled |
| `DECISIONS.md` | DEC-035 (control characters), DEC-036 (docs pages) |
| `DEVELOPMENT_PROGRESS.md` | Statuses, K-7..K-9, verification rows, this entry, approval log |

**Deviation worth naming:** `405` responses use the code `INVALID_REQUEST` because the contract defines no code for them (K-9). Content-type failures return 403 rather than 415, because §3.10 mandates 403 `FORBIDDEN`.

**Not done (by design):** no analysis, rewriting, grammar, tables, migrations, repositories or UI; no new dependency; no `ruff` (OQ-8 still unanswered); nothing outside the project root.

### 2026-12-07 — Build step 1 verified and closed (environment and foundation)

**Modified:**

| File | Reason |
|---|---|
| `README.md` | §6 replaced with the real launch, health-check, stop and test commands (build step 1 item 11); status banner corrected because it claimed no code existed |
| `FOLDER_STRUCTURE.md` | Status line and tree markers corrected: `requirements*.txt`, `.gitignore`, `.venv/`, `app/main.py`, `app/config.py`, `app/db/connection.py`, `app/schemas/health.py` now shown as existing; `run.bat` still planned (OD-10 unapproved) |
| `DEVELOPMENT_PROGRESS.md` | §1–§8 updated with the verified step 1 results; K-2/K-3 resolved, K-6 added (this entry) |
| `DECISIONS.md` | DEC-033 (transitive `opentelemetry-api`), DEC-034 (step 1 executed against the existing verified environment) |

**Created:** `data/logs/pip-after.txt` (global-interpreter proof required by build step 1 item 10).
**Deleted:** none. **Installed:** nothing. **`.venv` recreated:** no. **Global Python touched:** no.

**Deviation from the literal task text, recorded deliberately:**

1. `.venv`, `requirements*.txt`, `.gitignore` and the `app/` shell already existed from earlier unrecorded work (K-2). They were inspected and verified against the specification rather than recreated; recreating would have deleted working artifacts for no functional gain (DEC-034). Evidence of correctness: `pyvenv.cfg` shows the plain 3.13 interpreter, the lock file matches a real `pip freeze`, and 2 tests pass.
2. `app/db/connection.py` and `app/schemas/health.py` exist because build step 1 item 8 requires the health endpoint to report SQLite openability. They contain a connection factory and `SELECT 1` only — no tables, no migrations, no repositories, so the "no database-schema code" gate holds.
3. `app/config.py` already contains the step 2 threshold keys. This is configuration only (no logic) and was left untouched.

**Verified:** `pytest` 2 passed; `/api/v1/health` → 200 with the exact contract shape; global `pip list` diff empty; `GET /` → 404 as documented (no `index.html` until build step 6).

**Not done (by design):** no build step 2 work (no error handlers, middleware, logging module, validators), no `ruff` (OQ-8 unanswered), no `run.bat` (OD-10 unapproved), no `git init` (OQ-7 unapproved), no migrations, no frontend files, nothing outside the project root.

### 2026-12-07 — Build step 0 re-run: gate NOT passed; unrecorded build step 1 found (no code written)

**Modified:**

| File | Reason |
|---|---|
| `DEVELOPMENT_PROGRESS.md` | Record the build step 0 findings, the K-2 contradiction between the documents and the disk, K-3/K-4/K-5, the re-verification results, and the blocked state (§4) |

**Created:** none. **Deleted:** none. **Installed:** nothing. **`.venv` created:** no (one already existed).

**Findings:**

1. Every one of the 18 documents in `MASTER_BUILD_PROMPT.md` §1.5 is present.
2. Environment is healthy: CPython 3.13.15 plain install, no Conda anywhere in the environment, path clean, `data/` writable, port 8000 free.
3. The global interpreter is unchanged versus the recorded baseline (empty `pip list` diff).
4. **The acceptance gate fails on its first item.** A complete-looking build step 1 and part of build step 2 already exist: `.venv/` with fastapi/uvicorn/pytest/httpx installed, pinned `requirements*.txt` + `requirements.lock.txt`, `.gitignore`, the `app/` package with a working `/api/v1/health` endpoint, a SQLite connection helper, and `tests/api/test_health.py`. `pytest` passes 2/2 and the endpoint returns the documented shape.
5. None of that work is recorded in this file's change log, none has a gate report, and none has an approval entry in §8 (PROJECT_RULES G3, AI_WORKFLOW §6). `README.md` and `FOLDER_STRUCTURE.md` still say no code exists.

**Not done (by design):** no `.venv` created, nothing installed or upgraded, no `app/*.py` written, no build step 1 or 2 work started, no file deleted, nothing touched outside the project root.

**Decision required before anything else:** see §4 (accept as-is, verify-then-accept, or remove and redo).

### 2026-12-07 — Master build prompt rewritten as a 12-block prompt pack; build step 0 executed (no code)

**Modified:**

| File | Reason |
|---|---|
| `MASTER_BUILD_PROMPT.md` | Restructured into a copy-paste pack: §1 shared context, §2 how to use, §3 phase map (numbering unchanged, DEC-019), §4 twelve self-contained blocks, §5 the twenty rules, §6 what must never be cut from a block |
| `API_CONTRACT.md` | Section pointer corrected (`§2` → `§3`) to follow the new phase-map location |
| `DEVELOPMENT_PROGRESS.md` | Build step 0 results, K-1 environment finding (this entry) |

**Verified:** 12/12 blocks present, each with context, read-first list, task, gate, out-of-bounds, rules and finish paragraphs; 26 code fences balanced (12 blocks + 1 architecture diagram); no stale `§` references remain.

**Not done (by design):** no `.venv`, no dependency installed, no application code, nothing modified outside the project root.

### 2026-12-07 — Phase 2 documentation audit and master build prompt (no code)

**Created:**

| File | Reason |
|---|---|
| `DECISIONS.md` | Cited by five documents but did not exist; now holds 30 decisions, pending decisions, and rejected alternatives |
| `docs/OPEN_QUESTIONS.md` | Cited as Q1–Q12/OD ids but did not exist; now maps every open question with ID, default, and blocking phase |
| `docs/GLOSSARY.md` | Cited in `README.md` but did not exist |
| `docs/PHASE_2_SETUP_PLAN.md` | Cited in `ARCHITECTURE.md` TC-7 and `AI_WORKFLOW.md` but did not exist; now the approval-ready Phase 2 plan (nothing executed) |
| `MASTER_BUILD_PROMPT.md` | Required executable, self-contained build instructions (build steps 0–11) |
| Folder skeleton + `.gitkeep` placeholders | The approved structure existed only on paper |

**Modified (reason):** `README.md` (document map, status, build-step pointer), `PROJECT_CHARTER.md` (document count, build-step mapping, risks, assumption A1), `PROJECT_RULES.md` (Part G phase discipline), `REQUIREMENTS.md` (FR-055…FR-060, v1 scope split), `ARCHITECTURE.md` (offsets module, restore/backup flows, TC-9/TC-10), `FOLDER_STRUCTURE.md` (actual on-disk state, real root path, backups dir), `DESIGN_SYSTEM.md` (offline pill, busy overlay, history list, undo/redo keys, restore/backup UX), `API_CONTRACT.md` (403/504 codes, restore, backup, search filter, Origin/Host rule), `DATABASE_SCHEMA.md` (FK behaviour, insert order, list query, backup/recovery §10), `PERFORMANCE_REQUIREMENTS.md` (timeout code, DB/error-recovery benchmarks, evidence rules), `SECURITY_PRIVACY.md` (multipart exception, mandatory Host/Origin check, T12/T13, backups), `TESTING_STRATEGY.md` (undo/redo, history, backup tests, gate wording), `AI_WORKFLOW.md` (master prompt in checklist, section numbering fixed), `DEVELOPMENT_PROGRESS.md` (this entry).

**Not done (by design):** no application source code, no virtual environment, no package installation, no database, no changes outside the project root.


### 2026-12-07 — Phase 1 documentation created

**Created (all inside the new `WriteNatural/` directory):**

| File | Reason |
|---|---|
| README.md | Project overview and document map |
| PROJECT_CHARTER.md | Purpose, scope, goals, ethics, roadmap, risks |
| PROJECT_RULES.md | Mandatory rules for all contributors |
| REQUIREMENTS.md | Functional and non-functional requirements |
| ARCHITECTURE.md | Modular monolith design and data flow |
| FOLDER_STRUCTURE.md | Planned layout and conventions |
| DESIGN_SYSTEM.md | Tokens, components, accessibility |
| API_CONTRACT.md | Planned endpoints and error format |
| DATABASE_SCHEMA.md | Planned SQLite tables, indexes, migrations |
| PERFORMANCE_REQUIREMENTS.md | Proposed targets and measurement plan |
| SECURITY_PRIVACY.md | Privacy promises, threats, controls |
| TESTING_STRATEGY.md | Test levels, meaning-preservation QA |
| AI_WORKFLOW.md | Multi-assistant collaboration protocol |
| DEVELOPMENT_PROGRESS.md | This file |
| DECISIONS.md | Decision log |
| docs/GLOSSARY.md | Term definitions |
| docs/OPEN_QUESTIONS.md | Unresolved decisions and conflicts |
| docs/PHASE_2_SETUP_PLAN.md | Plan only for Phase 2 (nothing executed) |

**Modified:** none. **Deleted:** none.
**Not done (by design):** no code, no virtual environment, no package installation, no changes outside `WriteNatural/`.
**Not yet done:** cross-document consistency review by a human; approval.

## 8. Approval log

| Item | Approved by | Date |
|---|---|---|
| Phase 1 documents | (pending) | |
| Architecture | (pending) | |
| Design system | (pending) | |
| Database schema | (pending) | |
| Phase 2 start | (pending) | |
| Build step 1 execution (environment and foundation) | Human project owner (block 1 pasted) | 2026-12-07 |
| Build step 1 gate: 2 tests pass, health 200, global pip diff empty, no schema code | Verified by assistant, evidence in §6 | 2026-12-07 |
| Build step 2 execution (backend foundation) | Human project owner (step requested in chat) | 2026-12-07 |
| Build step 2 gate: 37 tests pass, 403 on foreign Host/Origin, no text in logs, no SQL in routers | Verified by assistant, evidence in §6 | 2026-12-07 |
| Build step 3 execution (text processing core) | Human project owner (block 3 pasted) | 2026-12-08 |
| Build step 3 gate: 149 tests pass, no I/O in core, emoji/accent offsets, chunk safety, baseline recorded | Verified by assistant, evidence in §6 | 2026-12-08 |
| Build step 3 gate approval | (pending) | |
| Build step 4 execution (rule-based rewriter) | Human project owner (block 4 pasted) | 2026-12-08 |
| Build step 4 gate: 438 tests pass, 182 regression pass, protected-token suite 100%, all meaning-risk triggers tested, zero-accepted byte-identical, no overlaps, protected sentences unchanged | Verified by assistant, evidence in §6 | 2026-12-08 |
| Build step 4 gate approval | (pending) | |
| Python interpreter for the project (K-1 / OQ-1) | (pending) | |
| DOCX import/export in v1 (OQ-6) | (pending) | |
