# OPEN QUESTIONS

Status: **Unresolved. Each item needs a human answer.** Items marked *blocking* must be answered before the phase named in "Blocks".

Rule: an AI assistant must not invent an answer to a blocking question. It may record a provisional default in `DECISIONS.md` and proceed only if the default is safe and reversible; otherwise it stops.

## 1. Environment and setup

| ID | Question | Provisional default | Blocks | Blocking? |
|---|---|---|---|---|
| OQ-1 (Q1) | Which exact Python version is installed? Is it plain Python, Anaconda, or both? | **ANSWERED 2026-12-07:** 3.13.15 (64-bit, plain install, no Conda); 3.14 also present, 3.11/3.12 absent. Human chose 3.13 → DEC-031 | Phase 2 | No |
| OQ-2 (Q2) | Where does the project permanently live? Current path is `.../College/Project/WN`. Should the folder be renamed to `WriteNatural`? | Keep the current folder; do not rename mid-project | Phase 2 | No |
| OQ-3 (Q3) | Exact CPU model, RAM, and free disk space of the demo machine | Targets stay as proposed until measured | Phase 3 benchmarks | No |
| OQ-7 (Q7) | Is Git used for this project? (No `.git` exists in the project root today.) | Add a project-local `.gitignore` in Phase 2 but do not run `git init` without approval | Phase 2 | No |
| OQ-8 (Q8) | Which formatter/linter to standardise on | `ruff` (format + lint) added to `requirements-dev.txt` only; skip if the human prefers zero dev dependencies | Phase 2 | No |
| OQ-10 (OD-10) | Should `run.bat` launcher script be included in v1? | Yes, a 5-line script that activates `.venv` and starts Uvicorn; requires approval | Phase 2 | No |

## 2. Product scope

| ID | Question | Provisional default | Blocks | Blocking? |
|---|---|---|---|---|
| OQ-4 (Q4) | Which exact grammar rules ship in v1? | The 10-rule initial list in §3 below | Phase 5 | No |
| OQ-5 (OD-3) | Vocabulary: curated list vs packaged lexicon | Curated list of ~150 entries in `app/rules/vocabulary.py` (DEC-015) | Phase 5 | No |
| OQ-6 | Is DOCX import/export (FR-005) in v1? | **ANSWERED 2026-12-07:** TXT only in v1; DOCX is post-v1 → DEC-032 | Phase 7 | No |
| OQ-11 | Should the app ship a dark theme in v1 (FR-054)? | COULD; build only if time allows after all MUST items | Phase 6 | No |
| OQ-12 (Q12) | Confirm no frontend automated tests in v1 | Confirmed default: manual checklist only (DEC-018) | Phase 9 | No |

## 3. Initial grammar rule list (for OQ-4)

Each rule must be: explainable in one sentence, pattern-based, and low false-positive.

1. Repeated word (`the the`).
2. Double space between words.
3. Space before punctuation (`word ,`) and missing space after a comma or period.
4. Sentence does not start with a capital letter.
5. `a` / `an` mismatch before a vowel or consonant sound (best effort).
6. Multiple punctuation marks (`!!`, `??`, `....`).
7. Lowercase `i` used as a pronoun.
8. Missing apostrophe in common contractions (`dont`, `cant`, `wont`, `isnt`).
9. Space inside parentheses or quotes.
10. Trailing whitespace at the end of a line.

Explicitly **not** detected in v1 (must be stated in the UI, `FR-023`): subject–verb agreement, article usage in complex noun phrases, tense consistency, comma splices, dangling modifiers, spelling beyond a small curated list.

## 4. Technical open decisions

| ID | Question | Provisional default | Blocks | Blocking? |
|---|---|---|---|---|
| OD-6 | Large documents: one response or streamed/chunked progress? | One response, paragraph-aligned chunking internally, 50,000-word limit | Phase 3, Phase 8 | No |
| OD-7 | Version cap per document, or full retention? | Full retention with a soft warning above 50 versions; setting `max_versions_per_document` defaults to 0 (unlimited) | Phase 7 | No |
| OD-8 | Offset conversion JS ↔ Python (see DEC-021) | Code-point offsets on the wire; one helper converts in the frontend | Phase 6 | No |
| OD-9 | Database file inside `data/` (portable) vs `%LOCALAPPDATA%` (safer) | Inside `data/`, excluded from version control and backed up per DEC-027 | Phase 7 | No |
| OD-11 | Confirm the append-only version-restore model (FR-059, DEC-029) rather than moving `current_version_id` backwards | Append-only, as documented | Phase 7 | No |

## 5. Approval questions

| ID | Question |
|---|---|
| OQ-13 | Does the human approve the documentation set as proposed? (PD-1) |
| OQ-14 | Does the human approve the dependency list in `docs/PHASE_2_SETUP_PLAN.md` §3? (PD-4) |
| OQ-15 | Does the human accept the honest limitations listed in `README.md` §7 and `TESTING_STRATEGY.md` §5? |
