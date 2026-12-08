# PROJECT RULES

These rules apply to **every** contributor: humans and AI coding assistants. If a rule conflicts with a user request, stop and ask the human project owner.

Rule keywords: **MUST** and **MUST NOT** are mandatory. **SHOULD** is strongly recommended; deviations need a note in `DECISIONS.md`.

---

## Part A. The 15 critical rules

| # | Rule | What it means in practice |
|---|---|---|
| 1 | Never change the approved architecture without explicit human approval. | The architecture is a modular monolith (ARCHITECTURE.md). Do not introduce microservices, queues, frameworks, or new layers on your own. |
| 2 | Never change the approved design system without explicit human approval. | Colors, fonts, spacing, and components come from DESIGN_SYSTEM.md. Do not add a CSS framework or new visual style. |
| 3 | Never change the database schema without documenting and approving the change. | Update DATABASE_SCHEMA.md, add a migration, log a decision, and get human approval **before** editing code. |
| 4 | Never modify unrelated files. | Touch only files needed for the current task. |
| 5 | Inspect existing files before editing them. | Read the file and search for existing helpers first. Do not edit from memory. |
| 6 | Never duplicate existing functionality unnecessarily. | Search the codebase for an existing function before writing a new one. |
| 7 | Never introduce dependencies without explaining why they are needed. | Add an entry to DECISIONS.md (reason, alternatives, size, license, offline impact) and get approval. |
| 8 | Never replace working code without reviewing its impact. | List callers, tests, and API consumers affected. Run tests before and after. |
| 9 | Never claim a feature is complete without testing it. | "Complete" means the relevant tests ran and passed, and the result is recorded in DEVELOPMENT_PROGRESS.md. |
| 10 | Preserve original user text. | The original is stored unmodified. Rewrites are separate versions. Never overwrite the original. |
| 11 | Never silently change the meaning of user content. | Every change is shown to the user and can be rejected. Risky changes carry a warning. |
| 12 | Maintain backward compatibility where practical. | Keep API paths and database columns stable. Breaking changes need a version bump and approval. |
| 13 | Keep code modular and maintainable. | Small functions, one responsibility per module, clear names, docstrings. |
| 14 | Document important technical decisions. | Add an entry to DECISIONS.md. |
| 15 | Report every changed file and explain why it was changed. | End every task with a list of changed files and a reason for each. |

---

## Part B. Environment and safety rules

| # | Rule |
|---|---|
| B1 | MUST NOT modify global Python installations. |
| B2 | MUST NOT modify existing Anaconda environments. |
| B3 | MUST use a project-specific virtual environment located inside the WriteNatural project directory (planned: `.venv/`). |
| B4 | MUST NOT run `pip install` outside the project virtual environment. Check that the environment is active first. |
| B5 | MUST NOT modify, move, or delete files outside the WriteNatural directory. |
| B6 | MUST NOT delete user data or the SQLite database file without explicit human approval. |
| B7 | MUST NOT use Docker, Kubernetes, or microservices. |
| B8 | MUST NOT call external APIs, cloud AI services, telemetry, or CDNs at runtime. |
| B9 | MUST bind the server to `127.0.0.1` only (never `0.0.0.0`) unless the human approves in writing. |
| B10 | MUST NOT commit secrets, personal documents, or the user database to version control. |

## Part C. Product integrity rules

| # | Rule |
|---|---|
| C1 | WriteNatural is a writing assistance tool. It MUST NOT include, advertise, or be tuned for AI-detector evasion. |
| C2 | The UI and docs MUST NOT claim text is "undetectable", "100% human", or "guaranteed to pass" any detector. |
| C3 | The system MUST NOT claim perfect semantic equivalence. It MAY say "no change in meaning was detected by our checks" only when the checks actually ran. |
| C4 | Protected tokens (names, numbers, dates, technical terms, quoted text, URLs, emails, code) MUST NOT be altered by any rewrite rule. |
| C5 | When a sentence cannot be safely rewritten, the system MUST leave it unchanged or attach a warning. |
| C6 | Each suggestion MUST be individually acceptable or rejectable by the user. |

## Part D. Coding standards (apply from Phase 2 onward)

| Topic | Standard |
|---|---|
| Python style | PEP 8; type hints on public functions; docstrings on modules and public functions |
| Formatting | `ruff format` + `ruff check` if approved in Phase 2 (see `docs/OPEN_QUESTIONS.md` OQ-8); until then, consistent 4-space indentation, max line length 100 |
| Naming | `snake_case` for Python, `camelCase` for JavaScript variables and functions, `kebab-case` for CSS classes and file names |
| Function size | SHOULD be under 40 lines; split otherwise |
| Error handling | No bare `except:`. Return structured errors defined in API_CONTRACT.md |
| Logging | Log events and error codes, never full user text (SECURITY_PRIVACY.md) |
| Comments | Explain why, not what |
| Magic numbers | Put thresholds in a single config module with documented defaults |
| JavaScript | Vanilla ES modules; no frameworks; no inline event handlers; never insert user text with `innerHTML` (use `textContent`) |
| Tests | Every rule or endpoint has at least one test; bug fixes add a regression test |

## Part E. Change management

1. **Small, reversible changes.** One feature or fix per task.
2. **Propose before large edits.** Significant changes (new module, API change, schema change, dependency, more than about 5 files) need a written proposal first.
3. **Decision log.** Record in DECISIONS.md.
4. **Progress log.** Update DEVELOPMENT_PROGRESS.md after every task.
5. **Document first.** If code and documents disagree, stop and ask which is correct; then fix the document or the code, not neither.
6. **Version control.** If Git is used (see `docs/OPEN_QUESTIONS.md` OQ-7), commits SHOULD be small, with messages stating the reason. There is no project-local repository yet.

## Part F. Definition of Done (for any task)

A task is done only when **all** are true:

- [ ] Code follows the architecture and design system.
- [ ] Relevant tests were written and run; results are recorded.
- [ ] No unrelated files were changed.
- [ ] Error cases were handled and tested.
- [ ] No new dependency was added without approval.
- [ ] Documents affected by the change were updated.
- [ ] DEVELOPMENT_PROGRESS.md was updated.
- [ ] A changed-files report was provided.

## Part G. Phase discipline (how work is sequenced)

| # | Rule |
|---|---|
| G1 | Work on exactly one build step from `MASTER_BUILD_PROMPT.md` at a time, and only after that step is approved. |
| G2 | Do not begin application code during the documentation phase. Documentation folders may be created; source files may not. |
| G3 | At the end of every build step: run the relevant checks, update `DEVELOPMENT_PROGRESS.md`, produce the phase report (`AI_WORKFLOW.md` §6), then **stop** and wait for human approval. |
| G4 | If a step's acceptance criteria cannot be met, report the gap; do not redefine the criteria. |
| G5 | An empty directory or `.gitkeep` file is structure, not implementation; adding `.py`, `.js`, `.html`, `.css`, or SQL files before approval is a rule violation. |

## Part H. Escalation: stop and ask the human when

- A rule here conflicts with the task.
- The task needs a new dependency, schema change, or API change.
- Existing code or documents contradict each other.
- A test fails and the cause is unclear after reasonable investigation.
- The workspace contains unexpected files or an existing project.
- Anything could delete or overwrite user data.
