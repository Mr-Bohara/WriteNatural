# SECURITY AND PRIVACY

Status: **Proposed controls, pending human approval.** Nothing is implemented or verified yet. Verification results go in section 10.

## 1. Privacy promises (what the project commits to)

| # | Promise | How it will be verified |
|---|---|---|
| P1 | User text is processed only on the user's computer. | Code review; network inspection during use |
| P2 | No cloud service, external AI API, analytics, or telemetry is used. | Dependency review; browser Network tab shows only `127.0.0.1` |
| P3 | Documents, history, settings, and protected terms are stored locally only. | Review of file locations |
| P4 | The app works with the network disabled after setup. | Offline test (PERFORMANCE_REQUIREMENTS.md section 8) |
| P5 | Logs never contain user text. | Log review; test that logs contain no sample text |
| P6 | The user can delete all stored data from inside the app. | FR-053 test |

Honest caveat: the **initial setup** needs internet to download dependencies. After that, none is needed.

## 2. Assets worth protecting

| Asset | Sensitivity |
|---|---|
| User documents and versions | High (may be personal or academic) |
| SQLite database file | High (contains all of the above in plain text) |
| Protected terms and settings | Low to medium (can reveal names) |
| Source code and docs | Low |

## 3. Threat model (local single-user app)

| ID | Threat | Likelihood | Control |
|---|---|---|---|
| T1 | Another machine on the network accesses the server | Medium if mis-bound | Bind to `127.0.0.1` only (PROJECT_RULES B9); document that `0.0.0.0` is forbidden |
| T2 | A malicious website in the user's browser calls the local API (cross-site request) | Medium | No permissive CORS; state-changing endpoints require `Content-Type: application/json` (single exception: multipart import, DEC-025); `Host` and `Origin` are validated against `127.0.0.1`/`localhost` on every state-changing request and failures return 403 `FORBIDDEN`; destructive endpoints need a confirmation body. **This check is a MUST for Phase 2, not an optional hardening step.** |
| T3 | Cross-site scripting (XSS) through user text or imported files shown in the UI | Medium | Insert text with `textContent`; escape any HTML; set a Content Security Policy (section 4) |
| T4 | Malformed or oversized input causes crash or memory exhaustion | Medium | Request size limits; validation; chunking; timeouts |
| T5 | SQL injection | Low | Parameterized queries only |
| T6 | Malicious `.docx` or `.txt` import (zip bombs, huge files, XML issues) | Low to medium | Max upload size (proposed 5 MB); read text only; reject unexpected content; keep python-docx updated; treat as optional feature |
| T7 | Supply-chain risk from dependencies | Low to medium | Few dependencies; pinned versions; justification per dependency; review before upgrades |
| T8 | Sensitive text leaks via logs or error messages | Medium | No user text in logs or errors (P5) |
| T9 | Data loss (corruption, accidental deletion) | Medium | Transactions, WAL, automatic pre-migration backup, in-app backup (FR-056), delete confirmations, documented recovery procedure (`DATABASE_SCHEMA.md` §10) |
| T10 | Another local user of the same PC reads the database file | Low | Out of scope for v1; rely on Windows user account permissions; see section 5 |
| T11 | Path traversal in import/export file names | Low | Never use client-supplied file names as paths; generate safe names |
| T12 | A backup file (plain-text database copy) is left somewhere the user forgets about | Low | Backups stay in the project `data/backups/`, are excluded from version control, and the UI states that erase-all does not delete them |
| T13 | A browser extension or another local process reads the local API or database | Low (accepted) | Not defended in v1: no auth, loopback only, Windows account permissions. Documented limitation, not a hidden gap |

## 4. Controls

### 4.1 Network
- Server listens on `127.0.0.1` only. The port is configurable and documented.
- Every request's `Host` header must resolve to `127.0.0.1` or `localhost` (including the port). A DNS-rebinding attack can otherwise make a public hostname resolve to loopback; this check blocks it.
- The frontend loads no external resources (fonts, scripts, images). Content Security Policy (proposed): `default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'`.
- Runtime code must not import or use libraries that make outbound requests (for example `requests` to external sites). Reviewed in each dependency decision.

### 4.2 Input handling
- Validate type, length, and encoding of all input at the API layer.
- Reject text beyond limits with 413.
- Reject null bytes and unsupported control characters. Policy (DEC-035): NUL, every C0 control except tab/newline/carriage return, and DEL are rejected with 422 `VALIDATION_ERROR`; text is never silently stripped.

### 4.3 Output handling
- JSON responses only for API endpoints.
- Frontend never uses `innerHTML` with user-derived strings. Diff rendering builds DOM nodes with `textContent`.

### 4.4 Data handling
- Original text is never overwritten (PROJECT_RULES rule 10).
- Deleting a document deletes its versions. "Erase all data" is available and confirmed.
- Backups: an in-app "Create backup now" action (FR-056) plus a documented manual copy procedure. Backups contain the same plain-text data and are the user's responsibility to store and delete.

### 4.5 Logging
- Allowed: timestamps, endpoint names, status codes, durations, error codes, text length counts.
- Forbidden: document text, titles, protected terms, file names from the user.
- Log files are local, size-limited (rotation proposed).

### 4.6 Dependencies
- Each dependency needs a DECISIONS.md entry covering: purpose, alternatives, size, license, maintenance status, whether it makes network calls.
- Pin versions in `requirements.txt`. Avoid packages that download models or data at runtime.

## 5. Encryption and authentication (decision)

| Topic | v1 decision | Reason |
|---|---|---|
| User authentication | None | Single-user local app bound to localhost |
| Database encryption at rest | Not included | Adds dependency and key-management complexity; Windows account protection and optional BitLocker are recommended instead |
| HTTPS | Not used | Traffic never leaves the loopback interface |

These are documented trade-offs, not oversights. They can be revisited with human approval.

## 6. Academic integrity and responsible use

WriteNatural is a writing assistant. The About screen will state that users are responsible for following their institution's rules on assistance and AI use. The project makes no claim about AI-detector outcomes (PROJECT_RULES C1, C2).

## 7. Incident handling (simple)

If a privacy or security flaw is found: stop feature work, record it in DEVELOPMENT_PROGRESS.md under "Issues", fix it with a regression test, and update this document.

## 8. Privacy checklist before any release

- [ ] Browser Network tab shows only localhost traffic during a full feature run.
- [ ] Offline test passed.
- [ ] Logs contain no user text (checked with a sample containing a unique marker string).
- [ ] No external URLs in HTML, CSS, or JS (searched).
- [ ] No telemetry or update checks.
- [ ] Database and logs are excluded from version control.
- [ ] `127.0.0.1` binding confirmed.
- [ ] CSP header present and no CSP violations in the console.

## 9. Compliance note

No legal compliance analysis (for example GDPR) has been performed. Because data never leaves the user's computer, exposure is expected to be low, but this has not been reviewed by a legal professional.

## 10. Verified results

| Date | Check | Result |
|---|---|---|
| 2026-12-07 | `127.0.0.1` binding only; `0.0.0.0` never used | Verified: server started with `--host 127.0.0.1`, log line `Uvicorn running on http://127.0.0.1:8000` |
| 2026-12-07 | Foreign `Host` rejected (T2, DNS rebinding) | `curl -H 'Host: evil.example.com'` → `403 FORBIDDEN` in the contract shape; loopback and `localhost` accepted (tests + live check) |
| 2026-12-07 | Foreign `Origin` on state-changing request rejected | `POST` with `Origin: http://evil.example.com` → `403 FORBIDDEN`; loopback origin and absent origin accepted |
| 2026-12-07 | Non-JSON body on state-changing request rejected | `Content-Type: text/plain` on `POST` → `403 FORBIDDEN`; multipart import path exempt (DEC-025) → reaches router |
| 2026-12-07 | CSP header present | `content-security-policy` header matches section 4.1 on success and on rejection responses |
| 2026-12-07 | Logs contain no user text (P5) | Marker-string test: text body, empty-text error and 500 exception message are absent from `data/logs/writenatural.log`; log holds method, path, status, duration, body bytes and error code only |
| 2026-12-07 | No outbound network code | `grep` for `requests`, `httpx`, `socket`, `urllib.request`, `http.client` in `app/` → none. Full offline test remains for build step 9 |
| 2026-12-07 | No third-party resources in the app shell | Auto docs (CDN-backed) disabled (DEC-036); `/docs` returns 404, OpenAPI served locally |
