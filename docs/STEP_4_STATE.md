# Build step 4 state — resume here

**Purpose:** one authoritative checkpoint for build step 4 (rule-based rewriter). If
any assistant or session stops mid-work, read this file first. It lists exactly what
exists, what was verified, and what remains.

Last updated: 2026-12-08. Status: build step 4 implemented and tested; **gate report
produced; awaiting human approval.**

## 1. Do not recreate these files

Created in build step 4 (all exist; edit, don't recreate):

| File | Responsibility |
|---|---|
| `app/rules/rewrite_rules.py` | Curated wordy phrases, sentence split, repeated-opening variation |
| `app/core/safety_checks.py` | Six meaning-risk triggers (TESTING_STRATEGY §5.6) |
| `app/core/rewriter.py` | Orchestrator: sentence guard, protected span, overlap resolution, warnings |
| `app/core/diff.py` | Word-level diff and compare meaning checks |
| `app/services/rewrite_service.py` | `rewrite_text`, `apply_suggestions` use-cases |
| `app/services/compare_service.py` | `compare_documents` use-case |
| `app/schemas/rewrite.py` | Request/response models for rewrite, apply, compare |
| `app/api/rewrite.py` | Router for POST `/rewrite`, `/rewrite/apply`, `/compare` |
| `tests/unit/test_rewrite_rules.py` | One rule at a time, positive/negative/edge |
| `tests/unit/test_rewriter.py` | Pipeline: guard, overlaps, warnings, isolation, unicode IDs |
| `tests/unit/test_safety_checks.py` | One trigger test per meaning-risk trigger |
| `tests/unit/test_diff.py` | Diff reconstruction and meaning checks |
| `tests/unit/test_rewrite_apply.py` | Zero-accepted identity, stale, overlap, CRLF preservation |
| `tests/api/test_rewrite.py` | Rewrite and apply endpoint tests |
| `tests/api/test_compare.py` | Compare endpoint tests |
| `tests/regression/test_regression_dataset.py` | 30-passage harness + protected-token suite |
| `tests/fixtures/regression/case_01_..case_30_` | `input.txt` and `expected_suggestions.json` per passage |

Modified in build step 4 (doc edits noted in DECISIONS.md §3):
- `app/config.py` — `rewrite_min_clause_words`, `rewrite_max_protected_terms`
- `app/core/repetition.py` — `sentence_opening_runs` (shared with the opening rule)
- `app/main.py` — include rewrite router
- `DECISIONS.md`, `API_CONTRACT.md`, `FOLDER_STRUCTURE.md`, `README.md`, `DEVELOPMENT_PROGRESS.md` — statuses, decisions, file markers
- `docs/STEP_3_STATE.md` — "build step 4 not started" line updated to reflect completed step 4

## 2. Verified evidence (do not repeat unnecessarily)

Run from the project root:

```bash
.venv/Scripts/python.exe -m pytest -q
# 438 passed, 1 third-party StarletteDeprecationWarning, exit 0 (2026-12-08)

.venv/Scripts/python.exe -m pytest tests/regression -q
# 182 passed: 30 expected-suggestion tests + 30 overlap + 30 protected-span + 30 guarded-sentence +
# 30 zero-accepted identity + 30 protected-token-survival + 1 unit count
```

Gate evidence: protected-token regression suite reported 100% (see report below); every
meaning-risk trigger has a test proving its warning appears; zero accepted suggestions
returns a byte-identical original; no rule changes negation count, modals or quantifiers;
no suggestion is returned that intersects a protected span; suggestions never overlap.

## 3. Remaining work in this step

- Human review and approval of the build step 4 gate report.

## 4. Explicitly NOT started (do not begin without approval)

Build step 5 (grammar and vocabulary). UI, database/schema, persistence.

## 5. Resume rules

1. Read `DEVELOPMENT_PROGRESS.md` §7 (top entry) before touching code.
2. Use the files listed above; never generate a second rewriter, safety-check module, diff
   module, or rewrite endpoint.
3. Rerun only the check affected by a change; rerun the full suite only before reporting the gate.
4. A failed test is fixed by correcting the cause, not by weakening the test.
5. Never report a target as a measurement; measured numbers live in `PERFORMANCE_REQUIREMENTS.md` §9.
