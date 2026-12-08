# ARCHITECTURE

Status: **Proposed baseline, pending human approval.** No code exists. Changing anything here requires explicit human approval (PROJECT_RULES.md rule 1).

## 1. Summary

WriteNatural is a **modular monolith**: one Python process (FastAPI served by Uvicorn) that exposes a JSON API and also serves static frontend files. The user opens `http://127.0.0.1:<port>` in a browser. Data is stored in one SQLite file. There are no external services.

```
 ┌────────────────────────── Browser (same computer) ──────────────────────────┐
 │  HTML5 + CSS3 + Vanilla JS  (editor, panels, diff view, accept/reject)      │
 └───────────────────────────────┬─────────────────────────────────────────────┘
                                 │ HTTP, JSON, localhost only (127.0.0.1)
 ┌───────────────────────────────▼─────────────────────────────────────────────┐
 │  Python process: Uvicorn + FastAPI                                          │
 │                                                                             │
 │  API layer (routers)  ──►  Service layer  ──►  Core engines                 │
 │  validation, errors        use-cases           analyzer, rewriter,          │
 │                                                grammar, vocabulary, tone    │
 │                              │                                              │
 │                              ▼                                              │
 │                        Repository layer ──► SQLite file (local)             │
 └─────────────────────────────────────────────────────────────────────────────┘
```

## 2. Layers and responsibilities

| Layer | Responsibility | May call | Must NOT |
|---|---|---|---|
| Frontend | UI, user input, rendering, debouncing, calling the API | API only | Contain analysis logic; talk to the database |
| API (routers) | HTTP parsing, input validation (size, type), error mapping, response shape | Services | Contain business rules; run SQL |
| Services | Orchestrate use-cases (analyze, rewrite, save document) | Core engines, repositories | Handle HTTP details |
| Core engines | Pure text-processing logic, no I/O | Other core utilities | Touch the database, network, or filesystem |
| Repositories | All SQL and persistence | SQLite via standard library `sqlite3` | Contain text-processing logic |
| Config | Thresholds, limits, paths | None | Hold secrets (there are none) |

Rule: dependencies point downward only. Core engines never import from API or repositories. This keeps the text logic testable without a server or database.

## 3. Core engine modules (planned)

| Module | Phase | Purpose |
|---|---|---|
| `tokenizer` | 3 | Split text into sentences and words with character offsets; handle abbreviations ("Dr.", "e.g.") |
| `protected` | 3 (built with the analyzer; used by rewriting in 4) | Detect protected tokens and return spans that rules must not touch |
| `statistics` | 3 | Counts and averages |
| `readability` | 3 | Flesch Reading Ease, Flesch-Kincaid Grade (needs a syllable estimator) |
| `repetition` | 3 | Repeated words, phrases, sentence openings |
| `structure` | 3 | Long sentence and run-on detection |
| `grammar` | 5 | Rule set; each rule is an isolated, testable unit |
| `vocabulary` | 5 | Offline alternatives lookup |
| `tone` | 5 | Formal/neutral rule lists |
| `rewriter` | 4 | Apply conservative rules; produce suggestions; guard with protected spans |
| `diff` | 4 | Word-level difference between original and suggestion |
| `safety_checks` | 4 | Meaning-risk checks (numbers, negations, named entities preserved) |
| `offsets` | 3 | Convert/validate character offsets; single source of truth for the code-point convention (DEC-021) |

### 3.1 Rule plug-in pattern

Every analysis, grammar, and rewrite rule follows one interface (described conceptually here; no code yet):

- **Input:** the text and its token/sentence structure, plus protected spans.
- **Output:** zero or more *findings* or *suggestions*, each with: rule id, character start/end, original snippet, replacement (if any), explanation, confidence, risk flag.
- **Isolation:** a rule that raises an error is skipped and reported (NFR-005); it never blocks other rules.
- **Registration:** rules are listed in one registry so adding a rule does not require editing unrelated code.

This keeps the system easy for beginners and for multiple AI assistants to extend safely.

## 4. Data flow: analyze and rewrite

1. User types; the frontend waits for the debounce delay (proposed 600 ms) then sends text to `POST /api/v1/analyze`.
2. API validates size and type, calls the analysis service.
3. Service runs tokenizer, protected-span detection, then each analysis rule.
4. Response returns statistics, readability, and a list of findings with offsets.
5. User clicks "Suggest improvements" → `POST /api/v1/rewrite`.
6. Rewriter returns suggestions (not a replaced text). Each suggestion has an id.
7. Frontend shows the comparison; user accepts or rejects each.
8. Final text = original + accepted suggestions only (FR-044). The frontend calls `POST /api/v1/rewrite/apply` so the server computes the result consistently (see API_CONTRACT.md).
9. User saves; the repository writes a document version in one SQLite transaction. Restoring an old version appends a new version (`POST .../versions/{n}/restore`, FR-059) rather than rewriting history.
10. Backups copy the database file through SQLite's backup API into `data/backups/` (FR-056). There is no restore endpoint (DEC-027).

**Statelessness:** analysis and rewrite endpoints are stateless; they do not store text unless the user saves a document. This supports the privacy promise.

## 5. Large documents

- Hard limit (proposed): 50,000 words per request/document (configurable; documented in API_CONTRACT.md).
- Text over a chunk threshold (proposed 2,000 words) is processed paragraph-aligned in chunks so memory and latency stay bounded.
- Chunk boundaries never split a sentence. Offsets are mapped back to the full document.
- Cross-chunk checks (repetition across chunks) use a bounded sliding window.
- Chunking behavior is verified in Phase 3 and Phase 8 (open decision OD-6 about streaming vs. one-shot response).

## 6. Concurrency

- Uvicorn runs a single worker process (proposed) to limit memory use.
- CPU-bound analysis is short for typical documents. For large documents, work runs in a thread pool or is chunked so the server stays responsive. Final choice is deferred to Phase 3 after benchmarking (OD-6).
- SQLite uses WAL mode (proposed) and short transactions; one local user means contention is not expected. One connection per request (standard library `sqlite3`), transactions kept short, `PRAGMA foreign_keys = ON` per connection.

## 7. Error handling

- All errors return the structured shape in API_CONTRACT.md (code, message, details).
- User-facing messages are plain English; technical detail goes to the local log.
- Unhandled exceptions return a generic 500 response without echoing user text.

## 8. Configuration

A single config module holds: host (`127.0.0.1`), port, maximum text size, chunk size, thresholds (long sentence length, repetition window), database path. Defaults are documented; no secrets exist.

## 9. Frontend structure (planned)

- Static HTML pages and ES modules; no bundler, no npm requirement for the running app.
- Modules by responsibility: `api` (fetch wrapper), `editor` (including undo/redo, FR-057), `analysis-panel`, `compare-view`, `documents` (list, search, history, restore), `settings`, `utils` (including the code-point ↔ UTF-16 offset helper, DEC-021).
- All server state lives in one in-memory text buffer + suggestion list per open document; nothing is persisted until Save.
- Rendering rule: user text is inserted with `textContent` or properly escaped, never raw `innerHTML` (SECURITY_PRIVACY.md).
- No external fonts or CDN assets; everything is served locally (offline requirement).

## 10. Extension points (future, not planned for v1)

- Optional local AI model: would be an additional engine behind the same suggestion interface, disabled by default, and added only after the evaluation in PERFORMANCE_REQUIREMENTS.md section 10 and human approval.
- Additional languages: would require a new tokenizer and rule sets; out of scope for v1.

## 11. Technical concerns and uncertainties (documented, not silently changed)

| ID | Concern | Status |
|---|---|---|
| TC-1 | Rule-based grammar checking has limited recall and precision. | Accepted; measured on sample dataset; limits shown to users |
| TC-2 | Vocabulary suggestions need an offline lexicon. Options: small curated list vs. a packaged lexicon (adds dependency/size/licensing). | Open (OD-3) |
| TC-3 | Syllable counting for readability is approximate for English. | Accepted; document the approximation |
| TC-4 | Sentence splitting is hard (abbreviations, decimals, quotes). | Handle common cases; test heavily |
| TC-5 | Tone adjustment with rules is shallow. | Limited to documented rule lists |
| TC-6 | FastAPI pulls in Pydantic and Starlette as transitive dependencies. | Accepted; versions pinned in Phase 2 |
| TC-7 | "Works offline" requires an initial internet connection for installing dependencies. | Documented in docs/PHASE_2_SETUP_PLAN.md |
| TC-8 | Semantic preservation cannot be proven by rules. | Mitigated by conservative rules, risk checks, warnings, user review |
| TC-9 | Offset units differ between Python and JavaScript. | Decided (DEC-021): code points on the wire, one conversion helper, tested on emoji/accents |
| TC-10 | No authentication means any local process can call the API. | Accepted for v1; loopback-only binding plus Origin/Host checks (SECURITY_PRIVACY.md T2, T13) |
