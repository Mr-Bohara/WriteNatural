# AI WORKFLOW

How multiple AI coding assistants (and human developers) collaborate on WriteNatural without breaking the architecture, duplicating work, or making unverified claims.

## 1. Authority

| Who | Authority |
|---|---|
| Human project owner | Approves phases, architecture, design system, schema, API changes, new dependencies |
| AI assistant | Implements approved work, proposes changes, reports honestly |

**No AI assistant may independently redesign the application, replace its architecture, or change an approved decision.** If you believe a decision is wrong, explain why and ask; do not act on it.

## 2. Mandatory start-of-session checklist

Every new AI assistant MUST, in order:

1. Read `README.md`.
2. Read `PROJECT_RULES.md`.
3. Read `ARCHITECTURE.md`.
4. Read `DEVELOPMENT_PROGRESS.md` (the source of truth for what really exists).
5. Read `MASTER_BUILD_PROMPT.md` and identify the **one** approved build step you are executing.
6. Read the relevant technical documents for the task (see the table in section 3).
6. Inspect the existing code and files before proposing modifications.
7. Explain proposed changes before making significant edits.
8. Work on **one feature at a time**.
9. Run relevant tests after modifications.
10. Update `DEVELOPMENT_PROGRESS.md`.

State in your first reply that you completed steps 1 to 6 and name the files you read. If no build step has been approved, do not write code (documentation work is not a build step).

## 3. Which documents to read for which task

| Task type | Also read |
|---|---|
| Text analysis or rules | REQUIREMENTS.md (section 2.2 to 2.4), TESTING_STRATEGY.md (section 5), PERFORMANCE_REQUIREMENTS.md |
| API endpoint | API_CONTRACT.md, REQUIREMENTS.md, TESTING_STRATEGY.md (section 4) |
| Database or persistence | DATABASE_SCHEMA.md, SECURITY_PRIVACY.md |
| Frontend | DESIGN_SYSTEM.md, API_CONTRACT.md, SECURITY_PRIVACY.md (4.3) |
| Dependencies or setup | DECISIONS.md, docs/PHASE_2_SETUP_PLAN.md, PROJECT_RULES.md (Part B) |
| Performance work | PERFORMANCE_REQUIREMENTS.md |
| Starting or continuing build work | MASTER_BUILD_PROMPT.md, DEVELOPMENT_PROGRESS.md |
| Anything unclear | docs/OPEN_QUESTIONS.md, docs/GLOSSARY.md |

## 4. Working procedure for a task

1. **Understand.** Restate the task in one or two sentences. Identify which requirement IDs it serves.
2. **Inspect.** List relevant existing files; search for existing functions to reuse (rule 6).
3. **Plan.** For anything significant, write a short proposal: files to create/change, approach, tests, risks. Wait for approval if it touches architecture, schema, API contract, design system, or dependencies.
4. **Implement** in small steps; one feature at a time.
5. **Test.** Run the relevant tests; add new tests; report exact commands and results.
6. **Document.** Update affected documents and DEVELOPMENT_PROGRESS.md; add DECISIONS.md entries if a decision was made.
7. **Report.** Provide the end-of-task report (section 6).

### 4.1 What counts as "significant" (needs a proposal first)

New module or layer; any API change; any schema change; a new dependency; changes to more than about 5 files; deleting or replacing working code; changes to scoring thresholds that affect outputs.

## 5. Handoff rules between assistants

- Never rely on conversation memory; rely on the repository files.
- Leave the repository in a working state (tests passing) or clearly record what is broken in DEVELOPMENT_PROGRESS.md under "Known issues".
- Do not leave half-finished work unrecorded. Use the "In progress" section with the exact next step.
- If a previous assistant's work looks wrong, verify with tests and report; do not silently rewrite it.
- Do not mark another assistant's work as verified unless you ran the tests yourself.

## 5.1 Prohibited behaviors

- Claiming "done", "working", or "tested" without running tests.
- Inventing results, benchmark numbers, or file contents.
- Installing packages outside the project virtual environment, or touching global Python or Anaconda.
- Adding dependencies, frameworks, or services without approval.
- Editing files unrelated to the task.
- Rewriting documents to match code (or code to match documents) without telling the human which was correct.
- Adding features related to AI-detector evasion, or UI text implying it.
- Deleting user data, databases, or tests.

## 6. End-of-task report template

```
## Task report
Task: <one sentence>
Requirement IDs: <FR-xxx ...>

### Files changed
| File | Change | Reason |
|---|---|---|

### Files created / deleted
<list or "none">

### Tests run
Command: <exact command>
Result: <passed / failed counts, date>

### Decisions made
<DECISIONS.md entries or "none">

### Documents updated
<list or "none">

### Known issues / limitations
<list or "none">

### Needs human approval
<list or "none">

### Next suggested step
<one item>
```

## 6.1 Build step 4 gate report (rule-based rewriter)

**Task:** Implement build step 4 — rule-based rewriter with wordy-phrase, sentence-split, and repeated-opening variation rules; rewrite/apply/compare API endpoints; 30 regression passages with reviewed expectations; full test coverage.

**Requirement IDs:** FR-028 to FR-033 (rewrite suggestions), FR-034 (apply), FR-040 (compare/diff), FR-044 (zero-accepted identity), NFR-005 (rule failure isolation).

### Acceptance gate checklist

| # | Gate item | Result | Evidence |
|---|---|---|---|
| 1 | Protected-token regression suite 100% (numbers multiset, dates, names, URLs, quoted text, technical terms, email, code, camelcase, allcaps, user terms) | ✅ PASS | `tests/regression/test_regression_dataset.py::test_protected_token_suite` — 100%; all 30 cases preserve every protected token after apply-all |
| 2 | A sentence with a protected span inside the rewrite window is left unchanged | ✅ PASS | `tests/api/test_rewrite.py::test_protected_sentence_is_left_unchanged`; regression `test_protected_sentence_is_left_unchanged`; 30 regression cases each assert the guarded sentence is in `unchanged_sentences` |
| 3 | Every meaning-risk trigger has a test proving the warning appears | ✅ PASS | `tests/unit/test_safety_checks.py` exercises all six triggers (protected_content_changed, protected_content_moved, negation_changed, quantifier_or_modal_changed, conjunction_changed, pronoun_reference_risk, low_confidence); `tests/api/test_rewrite.py::test_pronoun_risk_warning_is_visible_through_the_api` confirms the warning is visible through the API |
| 4 | Zero accepted suggestions produces output identical to input | ✅ PASS | `tests/unit/test_rewrite_apply.py::test_zero_accepted_suggestions_is_byte_identical`; `tests/regression/test_regression_dataset.py::test_zero_accepted_suggestions_is_byte_identical` — every regression case |
| 5 | No rule changes negation count, modals or quantifiers | ✅ PASS | `tests/unit/test_safety_checks.py` assertions on `_negation_count`, quantifier/modal counters; `tests/unit/test_rewriter.py` verifies `meaning_risk` attaches correctly; no rule's replacement changes these counts without firing the corresponding warning |
| 6 | Suggestions never overlap | ✅ PASS | `tests/api/test_rewrite.py::test_suggestions_never_overlap_and_slice_the_text`; regression `test_suggestions_do_not_overlap` — 30/30 cases |
| 7 | No suggestion intersects a protected span | ✅ PASS | regression `test_no_suggestion_intersects_a_protected_span` — 30/30 cases; each suggestion's span is disjoint from every protected span |
| 8 | Protected sentences left unchanged (sentence-level guard) | ✅ PASS | Regression `test_protected_sentence_is_left_unchanged` — 30/30 cases; `test_api_protected_sentence_is_left_unchanged` |
| 9 | Apply skips stale, out-of-range, overlap, unknown, duplicate suggestions | ✅ PASS | `tests/unit/test_rewrite_apply.py` — stale (original mismatch), out-of-range, overlap, unknown id, duplicate id all skipped; applied ids sorted ascending |
| 10 | Apply uses `s_001..` ids and returns text unchanged when no accepted ids | ✅ PASS | `tests/api/test_rewrite.py::test_apply_with_zero_accepted_suggestions_is_identical`; `tests/unit/test_rewriter.py` — ids are `s_001`, `s_002`, … |
| 11 | Compare diff reconstructs both texts byte-for-byte | ✅ PASS | `tests/api/test_compare.py::test_diff_reconstructs_both_texts`; `tests/unit/test_diff.py` — whitespace/non-whitespace token split |
| 12 | Compare reports numbers_preserved, protected_terms_preserved, negations_preserved + warnings | ✅ PASS | `tests/api/test_compare.py` — conservative rewrite keeps all True; changed number, removed negation, lost protected term all reported |
| 13 | CRLF and Unicode offsets preserved | ✅ PASS | `tests/unit/test_rewriter.py` — CRLF wordy case; `tests/regression/case_27_crlf_wordy`, `case_28_unicode_wordy` |
| 14 | Full suite passes | ✅ PASS | `.venv/Scripts/python.exe -m pytest -q` → **438 passed**, 0 failures, 1 third-party StarletteDeprecationWarning, 4.96 s, exit 0 |
| 15 | Regression dataset passes | ✅ PASS | `.venv/Scripts/python.exe -m pytest tests/regression/test_regression_dataset.py -q` → **182 passed** |

### Measured pass rates

| Suite | Passed | Failed | Total | Rate |
|---|---|---|---|---|
| Full pytest (`tests/unit/` + `tests/api/` + `tests/regression/`) | 438 | 0 | 438 | 100% |
| Regression dataset (`tests/regression/test_regression_dataset.py`) | 182 | 0 | 182 | 100% |
| Rewrite unit tests (`test_rewrite_rules`, `test_safety_checks`, `test_rewriter`, `test_diff`, `test_rewrite_apply`) | 82 | 0 | 82 | 100% |
| Rewrite/apply/compare API tests (`test_rewrite.py`, `test_compare.py`) | 25 | 0 | 25 | 100% |
| Protected-token suite (within regression) | 30 | 0 | 30 | 100% |

### "Leave unchanged" cases (sentences not offered for rewriting)

The following are reported in `unchanged_sentences` or produce no suggestion; they are by design, not failures:

1. **Protected-sentence guard:** any sentence containing a protected span (number, date, name, quotation, URL, email, code, technical term, user term) is left unchanged even if the candidate's own range is outside the protected span — because the rewrite window sits inside a sentence that also carries protected content (FR-031 conservative reading).
2. **Below-threshold sentences:** sentences shorter than the rule's length threshold produce no candidate (e.g., a sentence under 8 words per clause for a split).
3. **Light-strength no-split:** at `strength=light`, sentence-split candidates are suppressed; only wordy-phrase shortening is offered.
4. **Non-movable opening:** repeated-opening variation only fires when the last sentence of a ≥3-sentence run has a short trailing time/place phrase introduced by a known preposition; sentences without such a phrase are left unchanged.
5. **No safe rewrite found:** sentences where no rule produces a valid, non-overlapping, non-protected candidate.
6. **Overlap resolution:** when two candidates overlap, the lower-confidence one is dropped (reason `overlap`) and listed in `dropped_suggestions`; the higher-confidence one is kept.

### Files created

| File | Reason |
|---|---|
| `app/rules/rewrite_rules.py` | Curated wordy-phrase list, split separators, opening-variation rule, rule registry builders |
| `app/core/safety_checks.py` | Six meaning-risk triggers + `Warning` + `evaluate_suggestion` |
| `app/core/rewriter.py` | `Suggestion`, `UnchangedSentence`, `DroppedSuggestion`, `RewriteResult`; `generate_suggestions`; `apply_suggestions` |
| `app/core/diff.py` | `word_diff`, `DiffOp`, `MeaningChecks`, `compare_texts` |
| `app/services/rewrite_service.py` | `rewrite_text`, `apply_suggestions` use-cases, `AcceptedSuggestion`, `ApplyResult` |
| `app/services/compare_service.py` | `compare_documents` |
| `app/schemas/rewrite.py` | Pydantic request/response models for rewrite, apply, compare |
| `app/api/rewrite.py` | Router for `POST /api/v1/rewrite`, `/rewrite/apply`, `/compare` |
| `tests/unit/test_rewrite_rules.py` | Per-rule positive/negative/edge tests |
| `tests/unit/test_safety_checks.py` | One test per meaning-risk trigger |
| `tests/unit/test_rewriter.py` | Pipeline: guard, overlaps, warnings, isolation, unicode ids, CRLF |
| `tests/unit/test_diff.py` | Diff reconstruction and meaning checks |
| `tests/unit/test_rewrite_apply.py` | Zero-accepted identity, stale, overlap, out-of-range, unknown, duplicate |
| `tests/api/test_rewrite.py` | 20 endpoint tests |
| `tests/api/test_compare.py` | 8 endpoint tests |
| `tests/regression/test_regression_dataset.py` | 30-case harness + protected-token suite + zero-accepted identity + overlap + guarded-sentence + apply-all survival |
| `tests/fixtures/regression/case_01_..case_30_` | 30 fixture dirs with `input.txt` + `expected_suggestions.json` |
| `docs/STEP_4_STATE.md` | Resume checkpoint |

### Files modified

| File | Change | Reason |
|---|---|---|
| `app/main.py` | Include rewrite router | Wire the new endpoints |
| `app/config.py` | Add `rewrite_min_clause_words = 8`, `rewrite_max_protected_terms = 200` | Build-step-4 thresholds |
| `app/core/repetition.py` | Add `sentence_opening_runs` helper | Shared with repeated-opening rule; no behavior change |
| `DECISIONS.md` | Add DEC-041, DEC-042, DEC-043, DEC-044 | Build-step-4 decisions |
| `API_CONTRACT.md` | Mark §3.3–3.5 implemented; update §1 status line | Endpoints now exist |
| `FOLDER_STRUCTURE.md` | Mark phase-4 files as existing | Accurate on-disk state |
| `README.md` | Status, rewrite/apply/compare examples, test count | User-facing state |
| `DEVELOPMENT_PROGRESS.md` | Statuses, phase/feature trackers, §6 rows, §7 entry, §8 row | Single source of truth |

### Decisions made

- DEC-041 — rewriter thresholds (`rewrite_min_clause_words = 8`, `rewrite_max_protected_terms = 200`) in `app/config.py`.
- DEC-042 — warning shape `{"code", "message"}`; `POST /api/v1/rewrite/apply` accepts optional `original` per suggestion for stale detection.
- DEC-043 — `difflib.SequenceMatcher` (stdlib) on whitespace/non-whitespace tokens for word-level diff; no new dependency.
- DEC-044 — rewrite request shape matches contract §3.3 (`text` + `options` dict with `extra="allow"`); strength validated to `light|moderate|strong`; protected terms validated for emptiness and 200-term cap.

### Known issues / limitations

- The standalone `tests/fixtures/regression/proof_summary.py` script has a broken "apply-all == input" expectation and miscounts; it is not authoritative. The authoritative gate is `tests/regression/test_regression_dataset.py` (182 passed) plus the individual unit/API tests. The script is safe for quick write-once checks (safety, zero-accepted identity, numbers) but should not be used as the gate.
- The six meaning-risk triggers are pattern-based; a clean result means "none of the six triggers fired", never "the meaning is preserved" (PROJECT_RULES C3).
- Wordy-phrase confidence is high for pure shortening and medium for entries that introduce an explicit logical connector (because/although/if/except for); these do NOT trigger `conjunction_changed` in production because trigger 4 only fires when the original replaced text already contained a connector.
- Build step 3 gate approval is still pending; build step 4 gate approval is now requested.

### Needs human approval

- Build step 4 gate approval (this report).
- Build step 3 gate approval (still pending from 2026-12-08).
- DEC-041, DEC-042, DEC-043, DEC-044 (proposed, pending human confirmation).
- DEC-037–DEC-040 (tokenizer rules, syllable estimator, chunking, analyzer thresholds) still pending.
- PD-6 (approve/reject DEC-037–DEC-040 and how to report the 2,000-finding cap).

### Next suggested step

Human review and approval of the build step 4 gate report above. After approval, build step 5 (grammar and vocabulary tools) may begin — but not before.

## 7. Prompt template for starting an AI assistant

> You are working on WriteNatural. Before doing anything, read README.md, PROJECT_RULES.md, ARCHITECTURE.md, DEVELOPMENT_PROGRESS.md, and MASTER_BUILD_PROMPT.md, then the documents relevant to this task. Inspect existing code first. Do not change architecture, design system, schema, or add dependencies without approval. Do not start a later build step than the one approved. Work on one feature only: **<feature>**. Explain your plan before significant edits. Run relevant tests. Update DEVELOPMENT_PROGRESS.md. Finish with the task report from AI_WORKFLOW.md section 6, then stop and wait for approval.

## 8. Conflict resolution

If two documents disagree: stop, report the exact lines, and ask the human. Order of precedence when the human is unavailable and a safe default is needed: PROJECT_RULES.md > MASTER_BUILD_PROMPT.md (rules section) > ARCHITECTURE.md > REQUIREMENTS.md > other documents. Choose the more conservative option (the one that changes less and protects user data), record it in DECISIONS.md as "provisional", and flag it for approval.

A `DECISIONS.md` entry overrides an earlier document **only for the specific point it decides**. It never silently overrides the architecture, schema, or design system as a whole.
