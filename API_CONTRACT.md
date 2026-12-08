# API CONTRACT

Status: **In force for the endpoints that exist.** `GET /api/v1/health` (build steps 1-2), `POST /api/v1/analyze` (build step 3), and `POST /api/v1/rewrite`, `POST /api/v1/rewrite/apply`, `POST /api/v1/compare` (build step 4) are implemented and tested; every other endpoint below is planned. Changes need approval and a version note (PROJECT_RULES.md rule 12).

Phase markers below (for example "Phase 4") mean **project phases 1–9** (`PROJECT_CHARTER.md` §7), not master build steps. `MASTER_BUILD_PROMPT.md` §3 maps the two.

## 1. General conventions

| Topic | Convention |
|---|---|
| Base URL | `http://127.0.0.1:<port>` (port chosen in Phase 2; proposed 8000) |
| Prefix | `/api/v1` |
| Format | JSON, UTF-8, `Content-Type: application/json` |
| Authentication | None (local single-user app; see SECURITY_PRIVACY.md) |
| Offsets | Character offsets into the exact submitted text, **0-based, start inclusive, end exclusive**, counted in **Unicode code points** (DEC-021). The frontend converts to/from JavaScript UTF-16 indices with one shared helper (`frontend/js/utils.js`); a client must never send UTF-16 indices |
| Text limits (proposed) | Max 50,000 words and 500,000 characters per request; configurable |
| Timestamps | ISO 8601 UTC, for example `2026-12-07T10:15:00Z` |
| IDs | Integers for stored records; strings (`s_001`) for transient suggestions |
| Original text | Never modified or returned altered by any endpoint except as an explicit new suggestion/version |

## 2. Error format

All errors use one shape:

```json
{
  "error": {
    "code": "TEXT_TOO_LONG",
    "message": "The text is longer than the 50,000 word limit.",
    "details": { "max_words": 50000, "received_words": 61234 }
  }
}
```

| HTTP | `code` | When |
|---|---|---|
| 400 | `INVALID_REQUEST` | Malformed JSON or missing field |
| 404 | `NOT_FOUND` | Document or version does not exist |
| 409 | `CONFLICT` | Version conflict when saving |
| 413 | `TEXT_TOO_LONG` | Exceeds limits |
| 403 | `FORBIDDEN` | Origin/Host check failed or confirmation token missing |
| 422 | `VALIDATION_ERROR` | Field present but invalid (for example empty text) |
| 500 | `INTERNAL_ERROR` | Unexpected failure (message never includes user text) |
| 503 | `DATABASE_UNAVAILABLE` | SQLite cannot be opened or written |
| 504 | `TIMEOUT` | The request exceeded the server time limit (DEC-024) |

## 3. Endpoints

### 3.1 `GET /api/v1/health`

Response 200:
```json
{ "status": "ok", "version": "0.1.0", "database": "ok" }
```
Used by tests and launch scripts. Phase 2.

### 3.2 `POST /api/v1/analyze`  (Phase 3 — implemented in build step 3; extended in 5)

Request:
```json
{ "text": "The the cat sat on the mat. It was very very nice.", "options": { "language": "en" } }
```
Response 200:
```json
{
  "statistics": { "characters": 50, "words": 12, "sentences": 2, "paragraphs": 1, "avg_words_per_sentence": 6.0 },
  "readability": { "flesch_reading_ease": 100.2, "flesch_kincaid_grade": 1.1, "method_note": "Approximate; syllables are estimated." },
  "findings": [
    {
      "id": "f_001",
      "rule_id": "repetition.adjacent_word",
      "category": "repetition",
      "severity": "warning",
      "start": 0, "end": 7,
      "snippet": "The the",
      "message": "The word \"the\" is repeated.",
      "suggestion": "The"
    }
  ],
  "skipped_rules": [],
  "processing_ms": 12
}
```
The numbers above are **illustrative examples of shape only**, not computed results.

Notes:
- `category`: `grammar | repetition | structure | readability | vocabulary | style`.
- `severity`: `info | warning | error`.
- `skipped_rules`: rule ids that failed internally (NFR-005).

### 3.3 `POST /api/v1/rewrite`  (Phase 4 — implemented in build step 4)

Returns **suggestions**, never a silently replaced text.

Request:
```json
{
  "text": "...",
  "options": { "strength": "light", "tone": "neutral", "protected_terms": ["FastAPI", "Maria Gonzalez"] }
}
```
Response 200:
```json
{
  "suggestions": [
    {
      "id": "s_001",
      "rule_id": "rewrite.wordy_phrase",
      "start": 120, "end": 143,
      "original": "in order to",
      "replacement": "to",
      "explanation": "\"in order to\" can usually be shortened to \"to\".",
      "confidence": "high",
      "meaning_risk": false,
      "warnings": []
    }
  ],
  "unchanged_sentences": [
    { "start": 200, "end": 260, "reason": "No safe rewrite found." }
  ],
  "protected_spans": [ { "start": 10, "end": 22, "kind": "name" } ],
  "dropped_suggestions": [],
  "processing_ms": 40
}
```
Rules:
- Suggestions never overlap; if two rules overlap, the higher-confidence one is kept and the other is listed in `dropped_suggestions` as `{ "rule_id", "reason": "overlap" }`.
- A suggestion whose span intersects a protected span MUST NOT be returned.

### 3.4 `POST /api/v1/rewrite/apply`  (Phase 4 — implemented in build step 4)

Computes the final text from the original and a list of accepted suggestion ids.

Request:
```json
{ "text": "...", "suggestions": [ {"id":"s_001","start":120,"end":143,"replacement":"to"} ], "accepted_ids": ["s_001"] }
```
Response 200:
```json
{ "text": "...final text...", "applied": ["s_001"], "skipped": [] }
```
Replacements are applied from the end of the text to the start so offsets stay valid. A suggestion whose original snippet no longer matches the text at its offsets is skipped and listed in `skipped`.

### 3.5 `POST /api/v1/compare`  (Phase 4 — implemented in build step 4)

Request: `{ "original": "...", "revised": "..." }`
Response: word-level diff as an ordered list of `{ "op": "equal|insert|delete", "text": "..." }` plus `meaning_checks`:
```json
{
  "diff": [ { "op": "equal", "text": "We went " }, { "op": "delete", "text": "in order to " }, { "op": "insert", "text": "to " } ],
  "meaning_checks": {
    "numbers_preserved": true,
    "protected_terms_preserved": true,
    "negations_preserved": true,
    "warnings": []
  }
}
```

### 3.6 `GET /api/v1/vocabulary/{word}`  (Phase 5)

Response: `{ "word": "big", "alternatives": [ { "word": "large", "note": "neutral" } ] }`. Returns an empty list if none.

### 3.7 Documents (Phase 7)

| Method and path | Purpose | Success |
|---|---|---|
| `GET /api/v1/documents?limit=&offset=&q=` | List documents (title, updated time, word count of the current version; no full text). Optional `q` filters titles (FR-055). `word_count` is read from the current version row (DEC-022) | 200 |
| `POST /api/v1/documents` | Create `{ "title", "text" }` | 201 |
| `GET /api/v1/documents/{id}` | Get document with current version text | 200 |
| `PATCH /api/v1/documents/{id}` | Rename or save new version `{ "title"?, "text"?, "base_version"? }` | 200 |
| `DELETE /api/v1/documents/{id}` | Delete document and its versions; requires `{ "confirm": "DELETE" }` | 204 |
| `GET /api/v1/documents/{id}/versions` | List versions | 200 |
| `GET /api/v1/documents/{id}/versions/{n}` | Get one version | 200 |
| `POST /api/v1/documents/{id}/versions/{n}/restore` | Create a new version whose content is version `n` (`source: restore`); previous versions are kept (FR-059, DEC-029) | 201 |
| `POST /api/v1/documents/{id}/export?format=txt|docx` | Export current text (docx only if FR-005 is built) | 200 file |
| `POST /api/v1/documents/import` | Import `.txt` (and `.docx` if built) via multipart upload | 201 |

Saving with a stale `base_version` returns 409 `CONFLICT`.

### 3.8 Backup (Phase 7, FR-056)

| Method and path | Purpose | Success |
|---|---|---|
| `POST /api/v1/backup` | Copy the SQLite database to `data/backups/<timestamp>.db` using SQLite's backup API (safe with WAL) | 201 `{ "file": "writenatural-2026-12-07T101500Z.db", "size_bytes": 52480 }` |

There is **no restore endpoint**. Restoring is a documented offline procedure (close the app, replace `data/writenatural.db`) because an in-app destructive restore is unsafe for beginners (DEC-027).

### 3.9 Settings (Phase 7)

| Method and path | Purpose |
|---|---|
| `GET /api/v1/settings` | Return all settings as key/value pairs |
| `PUT /api/v1/settings` | Update known keys; unknown keys return 422 |
| `GET /api/v1/protected-terms` | List user protected terms |
| `POST /api/v1/protected-terms` | Add `{ "term": "FastAPI" }` |
| `DELETE /api/v1/protected-terms/{id}` | Remove |
| `DELETE /api/v1/data` | Erase all user data (requires `{ "confirm": "DELETE" }`); does not delete backup files, which the UI states |

### 3.10 Security requirement for state-changing requests

Every state-changing request except the multipart import in §3.7 must be `Content-Type: application/json` and carry a same-origin `Origin` (or an absent `Origin` for non-browser clients) that resolves to the local app. Requests failing this check return 403 `FORBIDDEN` (see §2). This is CSRF mitigation for a no-auth local server (SECURITY_PRIVACY.md T2, DEC-025).

## 4. Static files

`GET /` serves `frontend/index.html`. Frontend assets are served from `/static/...`. No CORS configuration is needed because the frontend and API share one origin. Do not enable permissive CORS.

FastAPI's generated `/docs` and `/redoc` pages are disabled because they load assets from a CDN (DEC-036). The OpenAPI document is served locally at `GET /api/v1/openapi.json`.

Every 4xx/5xx response, including those produced before routing (bad `Host`, foreign `Origin`, non-JSON body), uses the error shape in §2.

## 5. Versioning and compatibility

- Path version `/api/v1`. Additive changes (new optional fields) are allowed within v1.
- Removing or renaming fields requires a new version or human-approved migration.
- Clients ignore unknown response fields.

## 6. Contract testing

Each endpoint will have tests for: success, validation failure, size limit, and error shape (TESTING_STRATEGY.md section 4). Example JSON above must be turned into test fixtures in the phase that builds the endpoint.
