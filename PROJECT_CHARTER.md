# PROJECT CHARTER: WriteNatural

| Field | Value |
|---|---|
| Document status | Draft for human approval |
| Phase | 1 (Planning and documentation) |
| Last updated | 2026-12-07 |

## 1. Purpose

Build a local, privacy-respecting writing assistant that helps people improve their own English text and lets them **see and control** every change made.

## 2. Problem statement

Many writing tools require an internet connection, send text to cloud services, or silently rewrite text so the author loses control. Students and general writers need a tool that works offline, explains what it finds, and never changes meaning without showing the change.

## 3. Goals

| ID | Goal | How we will know (see section 6) |
|---|---|---|
| G1 | Help users improve grammar, readability, and clarity | Rule coverage measured on a fixed sample dataset |
| G2 | Work fully offline after initial setup | Offline test with network disabled (TESTING_STRATEGY.md) |
| G3 | Keep user data local | Security review and network-traffic check |
| G4 | Run on 8 GB RAM Windows 11 | Measured memory and latency (PERFORMANCE_REQUIREMENTS.md) |
| G5 | Preserve meaning and protected content | Protected-token tests pass at 100% |
| G6 | Be understandable by a beginner developer | Documentation review; modular code |

## 4. Non-goals (explicitly out of scope for version 1)

- Evading, bypassing, or "beating" AI-content detectors. This is a permanent non-goal.
- Cloud processing, accounts, user login, or sync.
- Languages other than English.
- Large language models or any model requiring a GPU.
- Docker, Kubernetes, microservices, message queues.
- Mobile apps, browser extensions, or desktop installers (a Phase 9 demo may use a simple launcher script; to be decided).
- Plagiarism checking.
- Real-time collaboration.

## 5. Ethical position

WriteNatural improves the clarity and quality of text the user already owns or is authorized to edit.

- The application and its documentation must **never** state or imply that output is undetectable by AI detectors.
- Phase 4 rewriting must be designed around readability and clarity, not around statistical evasion of detectors. No feature may be justified by "lower detector score".
- The user interface should avoid wording such as "bypass", "undetectable", or "100% human".
- Users remain responsible for how they use their text, including academic integrity rules at their institution. A short notice to this effect should appear in the About screen (Phase 6).

## 6. Success criteria (proposed, to be confirmed at approval)

| ID | Criterion | Verification |
|---|---|---|
| SC1 | All MUST requirements in REQUIREMENTS.md pass their tests | pytest report plus manual checklist |
| SC2 | Protected tokens (names, numbers, dates, technical terms) unchanged in 100% of regression cases | Regression dataset |
| SC3 | The app starts and all features work with the network disabled | Offline test log |
| SC4 | Performance targets in PERFORMANCE_REQUIREMENTS.md met or deviations approved | Benchmark results recorded |
| SC5 | No third-party network calls at runtime | Network inspection |
| SC6 | A first-time user can analyze, rewrite, compare, accept/reject, and save a document without help | Usability walkthrough |

## 7. Roadmap and exit criteria

| Phase | Name | Main output | Exit criteria |
|---|---|---|---|
| 1 | Planning and documentation | 16 root documents plus `docs/` (3 supporting files) | Human approves documents |
| 2 | Foundation and environment setup | Project skeleton, project-specific virtual environment, health endpoint, test runner | Server starts; health test passes; global Python untouched |
| 3 | Text analyzer | Tokenizer, sentence splitter, statistics, readability, repetition detection | Analyzer tests pass; benchmark recorded |
| 4 | Rule-based rewriter | Conservative rewrite rules, protected-token handling, diff output | Meaning-preservation tests pass |
| 5 | Grammar and vocabulary tools | Grammar rules, vocabulary suggestions, tone rules | Rule coverage measured on sample dataset |
| 6 | Frontend and dashboard | Editor, results panels, comparison view, accept/reject | UI meets DESIGN_SYSTEM.md; accessibility checklist done |
| 7 | Database and document management | SQLite persistence, history, versions, export | Migration tests pass; data survives restart |
| 8 | Testing, optimization, offline verification | Full test pass, benchmarks, offline test | Targets met or deviations approved |
| 9 | College demonstration release | Demo-ready build, user guide, demo script | Human sign-off |

Future (not planned in detail): advanced NLP, optional small local AI model after a documented performance evaluation.

**No phase may start until the previous phase is approved by a human.**

Build steps: `MASTER_BUILD_PROMPT.md` splits this roadmap into build steps 0–11 (for example Phase 2 above becomes build steps 1 and 2, and Phase 8 becomes build steps 9 and 10). Its §3 mapping table is normative (DEC-019); the phase names, gates, and exit criteria here remain the source of truth for *what* each phase must achieve.

## 8. Stakeholders and roles

| Role | Who | Responsibility |
|---|---|---|
| Product owner and approver | The human project owner | Approves phases, architecture, design system, schema changes |
| Implementers | Human developer and AI coding assistants | Build according to the documents |
| Reviewer | The human project owner (or delegate) | Reviews changes reported by assistants |

## 9. Assumptions

| ID | Assumption |
|---|---|
| A1 | Python 3.13 (64-bit) is available as a plain install, not only from Anaconda. **Verified 2026-12-07:** 3.13.15 at `...\Programs\Python\Python313`, no Conda, no 3.11/3.12 present (DEC-031). |
| A2 | Internet is available occasionally, enough for one-time dependency installation. |
| A3 | The user runs one instance of the app at a time, on one machine. |
| A4 | The user's browser is a current version of Chrome, Edge, or Firefox. |
| A5 | Documents are typically under 10,000 words; 50,000 words is the proposed upper limit. |
| A6 | The project is for personal and college demonstration use. |

## 10. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Rule-based rewriting changes meaning | Medium | High | Protected tokens, conservative rules, "leave unchanged" fallback, warnings, accept/reject |
| R2 | Grammar rule coverage is too narrow | High | Medium | Measure coverage; communicate limits in the UI |
| R3 | Vocabulary suggestions need an offline lexicon and licensing/size is undecided | Medium | Medium | Open decision OD-3; start with a small curated list |
| R4 | Performance targets unachievable on 8 GB RAM | Low | Medium | Benchmark early (Phase 3); chunk processing |
| R5 | Scope creep from adding features | Medium | Medium | PROJECT_RULES.md; phase gating |
| R6 | AI assistants drift from architecture | Medium | High | AI_WORKFLOW.md; mandatory reading; progress log |
| R7 | Feature naming ("humanizer") is misread as detector evasion | Medium | High | Rename in UI and docs (DEC-010); Charter section 5 |
| R8 | Dependency installation interferes with existing Python/Anaconda | Low | High | Project-specific `.venv` only; baseline `pip list` comparison gate in Phase 2 |
| R9 | Documentation drifts from the built system | Medium | Medium | `MASTER_BUILD_PROMPT.md` + `AI_WORKFLOW.md` reporting; "document first" rule |

## 11. Approval

| Item | Status |
|---|---|
| Charter approved by human | NOT YET APPROVED |
