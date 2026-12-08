# Build step 3 state — resume here

**Purpose:** one authoritative checkpoint for build step 3 (text processing
core). If any assistant or session stops mid-work, read this file first. It
lists exactly what exists, what was verified, and what remains — so nothing is
recreated and no work is duplicated.

Last updated: 2026-12-08. Status: build step 3 implemented and tested; **gate
approval pending; build step 4 must not start.**

## 1. Do not recreate these files

Created in build step 3 (all exist; edit, don't recreate):

| File | Responsibility |
|---|---|
| `app/core/offsets.py` | DEC-021 span validation and code-point ↔ UTF-16 conversion |
| `app/core/tokenizer.py` | Paragraph, sentence and word segmentation with offsets |
| `app/core/findings.py` | Shared `Finding` value object and category/severity sets |
| `app/core/statistics.py` | FR-010 counts |
| `app/core/readability.py` | FR-011 Flesch scores and syllable estimator |
| `app/core/repetition.py` | FR-012 / FR-013 repetition rules |
| `app/core/structure.py` | FR-014 long-sentence and run-on candidates |
| `app/core/protected.py` | Protected spans shared with build step 4 rewriting |
| `app/core/registry.py` | Rule registration and NFR-005 failure isolation |
| `app/services/analysis_service.py` | Orchestration, chunking, global offset remap, `processing_ms` |
| `app/schemas/analysis.py` | Analyze request/response contract models |
| `app/api/analyze.py` | `POST /api/v1/analyze` router only |
| `tests/unit/test_offsets.py` | Offset/conversion tests including emoji + accent |
| `tests/unit/test_tokenizer.py` | Tokenizer + TESTING_STRATEGY §7 edge cases |
| `tests/unit/test_statistics.py` | Count tests |
| `tests/unit/test_readability.py` | Hand-calculated known-answer tests |
| `tests/unit/test_repetition.py` | Adjacent/nearby/opening repetition tests |
| `tests/unit/test_structure.py` | Long sentence and run-on tests |
| `tests/unit/test_protected.py` | Protected-span tests |
| `tests/unit/test_registry.py` | Rule-failure isolation tests |
| `tests/unit/test_chunking.py` | Chunk-boundary and global-offset tests |
| `tests/api/test_analyze.py` | Contract-shape, limits, offsets, edge-case API tests |
| `benchmarks/benchmark_analysis.py` | Measured baseline at all five sizes |
| `benchmarks/results_baseline.json` | Raw benchmark output |
| `benchmarks/RESULTS.md` | Recorded results, targets separated |

Modified in build step 3: `app/main.py` (router include), `app/config.py`
(thresholds + body-size limit), `app/middleware.py` (Content-Length guard K-7),
`app/schemas/text.py` (shared `validate_text_value`), plus the project documents
listed in `DEVELOPMENT_PROGRESS.md` §7.

## 2. Verified evidence (do not repeat unnecessarily)

Run from the project root:

```bash
.venv/Scripts/python.exe -m pytest -q
# 149 passed, 1 third-party StarletteDeprecationWarning, exit 0 (2026-12-08)

.venv/Scripts/python.exe benchmarks/benchmark_analysis.py --json benchmarks/results_baseline.json
# measured; see benchmarks/RESULTS.md

grep -rnE "import (sqlite3|requests|pathlib|os|socket|urllib|http\.client)" app/core/
# no matches; app/core has no I/O imports and no open()
```

Gate evidence: analyzer tests pass; readability matches hand calculations within
0.1; no I/O imports in `app/core/`; emoji/accent offsets covered with the same
code-point↔UTF-16 conversion the frontend will use; chunking keeps every
boundary on a sentence boundary and remaps findings to the full document; a
raising rule is skipped and listed in `skipped_rules`; a baseline benchmark is
recorded with targets and measurements separated.

## 3. Remaining work in this step

- Human review and approval of the build step 3 gate.
- Nothing else is outstanding for build step 3.

## 4. Explicitly NOT started (do not begin without approval)

Build step 4 (rewriter, diff, safety checks, rewrite endpoints, 30-passage regression dataset) is complete; see `docs/STEP_4_STATE.md` and the build-step-4 gate report in DEVELOPMENT_PROGRESS.md §7.
frontend, database repositories, ML/NLP dependencies.

## 5. Resume rules

1. Read `DEVELOPMENT_PROGRESS.md` §7 (top entry) before touching code.
2. Use the files listed above; never generate a second tokenizer, registry,
   readability module, or analyze endpoint.
3. Rerun only the check affected by a change; rerun the full suite only before
   reporting the gate.
4. A failed test is fixed by correcting the cause, not by weakening the test.
5. Never report a target as a measurement; measured numbers live in
   `benchmarks/RESULTS.md` and `PERFORMANCE_REQUIREMENTS.md` §9.
