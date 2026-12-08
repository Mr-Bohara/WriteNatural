# REQUIREMENTS

Status of all requirements: **Proposed, pending human approval.** Nothing here is implemented. Audited and extended on 2026-12-07 (see `DECISIONS.md` §2).

Priority: **MUST** (needed for version 1), **SHOULD** (important, may slip), **COULD** (nice to have).
Phase: the roadmap phase in which the requirement is planned to be delivered.

---

## 1. Users

| Persona | Description | Needs |
|---|---|---|
| Student writer | Writes essays and reports in English | Clear feedback, control over changes, offline use |
| General writer | Writes emails, posts, documents | Fast suggestions, tone adjustment |
| Developer/demo audience | Evaluates the project at college | Visible features, measurable results |

## 2. Functional requirements

### 2.1 Text input and documents

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-001 | The user can type or paste English text into an editor. | MUST | 6 |
| FR-002 | The user can create, name, save, open, and delete documents stored locally. | MUST | 7 |
| FR-003 | The original text is stored unmodified and is always recoverable. | MUST | 7 |
| FR-004 | The user can import plain text (.txt). | SHOULD | 7 |
| FR-005 | The user can import and export Word (.docx) files via python-docx. Complex formatting may be dropped; the user is told. | COULD | 7 |
| FR-006 | The user can export improved text as .txt (and .docx if FR-005 is built). | SHOULD | 7 |
| FR-007 | Version history: each accepted rewrite creates a new version; earlier versions can be viewed and restored. | SHOULD | 7 |

### 2.2 Analysis

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-010 | Compute counts: characters, words, sentences, paragraphs, average words per sentence. | MUST | 3 |
| FR-011 | Compute at least one readability score (proposed: Flesch Reading Ease and Flesch-Kincaid Grade Level). | MUST | 3 |
| FR-012 | Detect repeated words in close proximity (default window to be tuned; proposed 20 words, excluding stop words). | MUST | 3 |
| FR-013 | Detect repeated sentence openings (proposed: same first two words in three or more consecutive sentences). | SHOULD | 3 |
| FR-014 | Flag very long sentences (proposed threshold: more than 30 words) and possible run-ons. | MUST | 3 |
| FR-015 | Flag passive voice candidates (heuristic; false positives are expected and must be labeled "possible"). | SHOULD | 5 |
| FR-016 | Flag overused or vague words from a configurable list (for example "very", "really", "thing"). | SHOULD | 5 |
| FR-017 | Analysis output lists each issue with: type, location (character offsets), severity, explanation. | MUST | 3 |
| FR-018 | Analysis runs automatically after the user stops typing (debounced) and can be run manually. | MUST | 6 |

### 2.3 Grammar and vocabulary

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-020 | Detect a defined, documented set of common grammar and punctuation issues (initial list in docs/OPEN_QUESTIONS.md §3 (OQ-4); examples: double spaces, repeated words "the the", missing capital at sentence start, a/an mismatch, spacing around punctuation). | MUST | 5 |
| FR-021 | Each grammar issue has a suggested fix and a plain-English explanation. | MUST | 5 |
| FR-022 | Offer vocabulary alternatives for flagged words using an offline word list. | SHOULD | 5 |
| FR-023 | The system documents which grammar issues it does **not** detect. | MUST | 5 |

### 2.4 Rewriting and tone

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-030 | Produce rewrite suggestions using conservative rule-based transformations (examples: split overlong sentences at safe conjunctions, replace wordy phrases with concise equivalents from a curated list, vary repeated sentence openings where safe). | MUST | 4 |
| FR-031 | Protected tokens are never modified (see section 4). | MUST | 4 |
| FR-032 | When no safe rewrite exists, the sentence is left unchanged and a warning or note is attached. | MUST | 4 |
| FR-033 | Each suggestion carries a confidence label (proposed: high / medium / low) and a risk flag if the meaning might change. | MUST | 4 |
| FR-034 | Tone adjustment with at least two modes (proposed: "more formal", "more neutral/plain"), implemented through documented rule lists (for example contraction expansion, informal phrase replacement). Coverage limits are stated in the UI. | SHOULD | 5 |
| FR-035 | The user can choose rewrite strength (proposed: light / moderate). | COULD | 4 |

### 2.5 Comparison and review

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-040 | Show original and rewritten text side by side, with word-level differences highlighted. | MUST | 6 |
| FR-041 | The user can accept or reject each suggestion individually. | MUST | 6 |
| FR-042 | The user can accept all or reject all (with confirmation for accept-all). | SHOULD | 6 |
| FR-043 | Rejected suggestions are not re-offered unchanged in the same session. | COULD | 6 |
| FR-044 | The final text is computed from the original plus only the accepted suggestions. | MUST | 4 |
| FR-045 | Semantic change warnings are shown for risky edits (see TESTING_STRATEGY.md section 5). | MUST | 4 |

### 2.6 Settings and operation

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-050 | Settings stored locally (for example debounce delay, rewrite strength, theme). | SHOULD | 7 |
| FR-051 | The app shows clear, non-technical error messages. | MUST | 6 |
| FR-052 | A health endpoint reports server status and version. | MUST | 2 |
| FR-053 | The user can delete all stored data from within the app. | SHOULD | 7 |
| FR-054 | A dark theme is available. | COULD | 6 |

### 2.7 Requirements added during the Phase 2 documentation audit

These close gaps found in the audit: undo/redo, offline status, backup, version restore, and document search were named in the product scope but had no requirement or endpoint. They use new IDs so approved IDs never change meaning.

| ID | Requirement | Priority | Phase |
|---|---|---|---|
| FR-055 | The user can search their own documents by title (case-insensitive substring); no full-text indexing in v1. | COULD | 7 |
| FR-056 | The user can create a timestamped backup copy of the database from inside the app, and the user guide documents the manual restore procedure. | SHOULD | 7 |
| FR-057 | The editor supports undo and redo for text edits (in-memory, at least 50 steps), independent of saved document versions. | MUST | 6 |
| FR-058 | The status bar shows an offline/local indicator ("Offline · running locally"); it must not probe the network. | SHOULD | 6 |
| FR-059 | The user can restore an earlier version; restoring creates a new version (nothing is deleted) and asks for confirmation. | MUST | 7 |
| FR-060 | Every long-running action shows a busy state and can be cancelled or safely abandoned without losing typed text. | MUST | 6 |

## 3. Non-functional requirements

| ID | Category | Requirement | Priority |
|---|---|---|---|
| NFR-001 | Offline | After initial setup, every feature works with no network connection. | MUST |
| NFR-002 | Privacy | No user text leaves the machine. No runtime third-party requests. | MUST |
| NFR-003 | Platform | Runs on Windows 11 with 8 GB RAM using a project-specific virtual environment. | MUST |
| NFR-004 | Performance | Meets proposed targets in PERFORMANCE_REQUIREMENTS.md (to be verified by measurement). | MUST |
| NFR-005 | Reliability | A failure in one analysis rule must not crash the request; the rule is skipped and reported. | MUST |
| NFR-006 | Data safety | Database writes are transactional; a crash must not corrupt saved documents. | MUST |
| NFR-007 | Maintainability | Modules are independent and individually testable. | MUST |
| NFR-008 | Accessibility | Keyboard navigable; text contrast meets WCAG 2.1 AA (verified manually in Phase 8). | SHOULD |
| NFR-009 | Usability | A beginner can complete the main flow without documentation. | SHOULD |
| NFR-010 | Compatibility | Works in current Chrome, Edge, and Firefox. | SHOULD |
| NFR-011 | Security | Controls in SECURITY_PRIVACY.md implemented. | MUST |
| NFR-012 | Simplicity | Dependencies kept minimal; each new one justified in DECISIONS.md. | MUST |

## 4. Protected token requirements

The following MUST be detected and left unchanged by all rewrite, tone, and vocabulary operations:

| Category | Examples | Detection approach (proposed) |
|---|---|---|
| Numbers and quantities | `42`, `3.14`, `1,200`, `15%`, `$50` | Regular expressions |
| Dates and times | `12 March 2025`, `2025-03-12`, `3:30 PM` | Regular expressions (best effort; limits documented) |
| Proper nouns / names | `Maria Gonzalez`, `Kathmandu` | Capitalization heuristic away from sentence start; user-managed protected list |
| Technical terms | `FastAPI`, `SQLite`, `HTTP 404` | User-managed protected list; CamelCase and ALL-CAPS heuristics |
| Quoted text | `"to be or not to be"` | Quote-pair detection |
| URLs, emails, file paths | `https://example.com`, `a@b.com` | Regular expressions |
| Code-like text | `` `print(x)` `` | Backtick spans and indentation heuristics |

Known limitation: heuristic detection will miss some names and terms. The user-managed protected list lets the user add them. This is a documented limitation, not a hidden one.

## 5. Out of scope for version 1

See PROJECT_CHARTER.md section 4.

## 6. Version 1 scope split

The audit brief lists many capabilities. They are deliberately spread across releases rather than all landing in v1.

### 6.1 Version 1 — essential (all MUST requirements)

Text input and analysis (FR-001, FR-010–FR-014, FR-017, FR-018); conservative rewriting with protected tokens and explicit accept/reject (FR-030–FR-033, FR-031/032, FR-044, FR-045); comparison view (FR-040, FR-041); grammar rule set and documented limits (FR-020, FR-021, FR-023); documents with unmodified original and version history (FR-002, FR-003, FR-007 via FR-059); error handling and health (FR-051, FR-052); undo/redo (FR-057); busy states (FR-060); all MUST non-functional requirements (NFR-001–NFR-007, NFR-011, NFR-012).

### 6.2 Version 1 — optional (SHOULD/COULD, built only if time allows)

TXT import/export (FR-004, FR-006); vocabulary suggestions (FR-022) and passive/overused-word findings (FR-015, FR-016); repeated sentence openings (FR-013); tone modes (FR-034); accept-all/reject-all (FR-042); ignored suggestions (FR-043); settings (FR-050); erase-all-data (FR-053); dark theme (FR-054); search (FR-055); backup button (FR-056); offline status (FR-058).

### 6.3 Future versions (explicitly not v1)

DOCX support (FR-005) unless separately approved; rewrite strength (FR-035); any local AI model (`PERFORMANCE_REQUIREMENTS.md` §10); additional languages; plagiarism checking; collaboration; desktop packaging.

## 7. Traceability

Each requirement ID must appear in at least one test case before its phase's exit gate (TESTING_STRATEGY.md §11). Until then, status of every requirement is **Not started**.
