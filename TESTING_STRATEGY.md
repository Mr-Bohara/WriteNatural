# TESTING STRATEGY

Status: **Planned.** No tests exist. A feature may be called complete only after its tests ran and passed, with results logged in DEVELOPMENT_PROGRESS.md (PROJECT_RULES.md rule 9).

## 1. Goals

1. Catch regressions early and cheaply.
2. Protect users' meaning, names, numbers, dates, and technical terms.
3. Verify offline, privacy, and performance requirements with evidence.
4. Make rule behavior explicit and reviewable by beginners.

## 2. Test levels

| Level | Scope | Tool | Phase |
|---|---|---|---|
| Unit | One function or rule (tokenizer, each grammar rule, each rewrite rule, diff, offset conversion) | pytest | 3 to 5 |
| Integration | Service with real core engines; repository with a temporary SQLite database | pytest | 3 to 7 |
| API | Endpoint request/response, validation, errors (FastAPI test client) | pytest | 2 onward |
| Regression dataset | Fixed sample texts with expected outputs | pytest runner | 4 onward |
| Property/fuzz (light) | Random or odd input must not crash; protected tokens survive | pytest (plain loops; no extra dependency unless approved) | 4 to 5 |
| Performance | Benchmarks vs. proposed targets | scripts in `benchmarks/` | 3, 8 |
| Offline | Full run with the network disabled | Manual checklist | 8 |
| Security/privacy | Checklist in SECURITY_PRIVACY.md section 8 | Manual plus scripts | 8 |
| UI / manual | Checklist for user flows, accessibility | Manual | 6, 8 |

Test runner is pytest. Frontend automated tests are not planned for v1 (to avoid Node tooling, DEC-018); frontend behavior is verified through the manual checklist (docs/OPEN_QUESTIONS.md OQ-12).

## 3. Test design principles

- One behavior per test; descriptive names (`test_repeated_word_the_the_is_flagged`).
- Each rule has: positive cases (should fire), negative cases (must not fire), and edge cases (punctuation, quotes, abbreviations, empty input, Unicode).
- Tests use temporary databases, never the user's real database.
- Tests never require the internet.
- Every bug fix adds a regression test.

## 4. API tests (per endpoint)

For each endpoint: valid request; missing field; wrong type; empty text; text at the limit; text above the limit (413); error shape matches API_CONTRACT.md; response contains no user text in error messages; offsets valid and within bounds.

## 5. Quality assurance and meaning preservation

### 5.1 Original and rewritten comparison
- Every rewrite is expressed as suggestions with offsets, so the original is always available.
- `compare` produces a word-level diff; tests verify that applying all insert/delete operations to the original yields the revised text exactly.
- Tests verify that applying zero accepted suggestions returns text identical to the original (byte-for-byte).

### 5.2 Preservation of protected tokens
Checks (automated, run on every rewrite in the regression dataset):

| Check | Pass condition |
|---|---|
| Numbers | Multiset of numeric tokens identical before and after |
| Dates and times | Detected date strings identical before and after |
| Names and listed terms | Every protected span appears unchanged in the output |
| URLs, emails, paths | Identical |
| Quoted text | Content within quotation marks identical |
| Negations | Count of negation words (`not`, `no`, `never`, `n't`, `none`, `neither`) per sentence unchanged unless the suggestion is explicitly flagged |
| Modal strength | Replacements among `must/should/may/might/can` are never produced automatically |

Required result: 100% pass on the regression dataset. Any failure blocks the phase.

### 5.3 Grammar checks
- Each grammar rule has a test table of input, expected finding(s), expected fix.
- Measure per-rule precision and recall on the sample dataset; record in the progress log. Targets are set after the first measurement (not invented now).
- Rules with a high false-positive rate must be downgraded to "possible" severity or disabled by default.

### 5.4 Repetition checks
- Tests for adjacent duplicate words, near repeats within the window, repeated sentence starters, and stop-word exclusion.

### 5.5 Readability checks
- Known-answer tests for the readability formulas using hand-calculated examples (formula inputs are counts of words, sentences, syllables).
- Document the syllable estimator's known error rate on a sample word list (measured in Phase 3).

### 5.6 Semantic change warnings
Rule-based systems cannot prove meaning is preserved. The system therefore raises a **"Check meaning"** warning when any of these hold for a suggestion:

1. A number, date, name, or protected term would change or move.
2. Negation count changes.
3. Quantifiers or modals change (`all/some/most`, `must/may`).
4. A conjunction that changes logical relation is replaced (`but/because/although/so`).
5. Sentence is split or merged and the pronoun reference may change (heuristic).
6. Replacement comes from a low-confidence rule.

Tests verify each trigger produces the warning. The UI shows the warning; the user decides.

### 5.7 "Leave unchanged" behavior
Tests confirm: sentences with protected content in the span, quoted speech, code-like text, and sentences without a matching rule return `unchanged_sentences` entries or no suggestion, never a guess.

### 5.8 Accept/reject behavior
- Accept one, reject others: final text equals original plus only that edit.
- Accept all: equals the sequence of all non-overlapping edits applied end-to-start.
- Overlapping suggestions are never both returned.
- Stale suggestion (text changed) is skipped, not misapplied.
- Undo after applying suggestions restores the previous buffer exactly (FR-057); redo reapplies it.

### 5.9 Document and history behavior (FR-059, FR-056)
- Saving twice produces two versions; version 1 content is byte-identical to the first save.
- Restoring version 1 from version 3 creates version 4 with the original content and `source='restore'`; versions 2 and 3 still exist.
- Creating a backup writes a file that opens with `PRAGMA integrity_check` → `ok` and contains the same document count.
- Deleting a document requires a confirmation value and removes its versions; attempting deletion without confirmation returns a validation error.
- Erase-all leaves backup files untouched and the UI says so.

## 6. Regression dataset

| Item | Plan |
|---|---|
| Location | `tests/fixtures/regression/` |
| Content | Synthetic or properly licensed English passages (never private user documents) |
| Size (proposed start) | 30 passages of varied length and style (formal, casual, technical, narrative, with names, numbers, dates, quotes), growing over time |
| Per item | `input.txt`, `expected_findings.json`, `expected_suggestions.json` (or accepted outputs), and notes |
| Update policy | Expected outputs change only through an explicit reviewed commit with a reason; never "regenerated" blindly to make tests pass |
| Failure policy | A regression failure blocks completion of the task |
| Review | Human reviews dataset additions and any expected-output changes |

## 7. Edge-case checklist (must be covered by tests)

Empty text; whitespace only; one word; very long single sentence; no punctuation; ALL CAPS; mixed Unicode (accents, curly quotes, em dashes, emoji); Windows line endings (CRLF); tabs; text with URLs/emails; abbreviations ("Dr.", "e.g.", "U.S."); decimals ("3.5"); ellipses; nested quotes; lists and bullets; text at exactly the size limit; very large input.

## 8. Error-handling tests

Rule raises an exception → skipped and reported, other rules still run. Database locked or missing → 503 with a clear message. Corrupt or oversized import → 4xx, no crash. Frontend shows a friendly message for each error code.

## 9. Performance tests

Defined in PERFORMANCE_REQUIREMENTS.md. Results are recorded there (section 9), not here.

## 10. Offline and privacy tests

Checklists in PERFORMANCE_REQUIREMENTS.md section 8 and SECURITY_PRIVACY.md section 8.

## 11. Requirement traceability

Maintain a table (in Phase 8) mapping each REQUIREMENTS.md ID to test IDs and last result. A MUST requirement with no passing test is not complete.

| Requirement | Test IDs | Last result |
|---|---|---|
| (to be filled in during implementation) | | |

## 12. Test execution rules

1. Run relevant tests after every modification (AI_WORKFLOW.md §4, step 5).
2. Run the full suite before declaring a phase complete.
3. Do not weaken or delete a failing test to make it pass; fix the cause or escalate.
4. Record: command run, number passed/failed, date, in DEVELOPMENT_PROGRESS.md.

## 13. Phase exit gates

| Phase | Gate |
|---|---|
| 2 | Health endpoint test passes; the global environment is untouched (baseline vs. after `pip list` diff is empty, per `docs/PHASE_2_SETUP_PLAN.md` §2); Origin/Host check rejects a foreign origin |
| 3 | Analyzer unit tests and known-answer readability tests pass; baseline benchmark recorded |
| 4 | Protected-token regression 100%; accept/reject tests pass |
| 5 | Per-rule precision/recall recorded; limits documented |
| 6 | Manual UI checklist and accessibility checks complete |
| 7 | Migration, persistence, restore-version, backup-integrity, and delete-confirmation tests pass; restart persistence verified; `EXPLAIN QUERY PLAN` recorded |
| 8 | Full suite, benchmarks, offline and privacy checklists complete |
| 9 | Human demonstration sign-off |
