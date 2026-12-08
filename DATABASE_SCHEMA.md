# DATABASE SCHEMA

Status: **Proposed, pending human approval.** No database exists. After approval, any change requires documentation, a migration, a DECISIONS.md entry, and human approval (PROJECT_RULES.md rule 3).

## 1. Technology and conventions

| Topic | Decision |
|---|---|
| Engine | SQLite 3 (single file `data/writenatural.db`) |
| Access | Python standard library `sqlite3` through the repository layer only (no ORM in v1, to avoid a dependency; see DEC-007) |
| Journal mode | WAL (proposed), `PRAGMA foreign_keys = ON` on every connection |
| Text encoding | UTF-8 |
| Timestamps | ISO 8601 UTC text (`TEXT`) |
| Primary keys | `INTEGER PRIMARY KEY` (rowid alias) |
| SQL safety | Parameterized queries only; never build SQL by string concatenation with user input |
| Migrations | Numbered SQL files applied in order; version stored in `schema_migrations` |

## 2. Entity overview

```
documents 1 ──── * document_versions 1 ──── * analysis_runs
    │                                     
    └── (current_version_id → document_versions.id)

protected_terms        (user-defined; global)
settings               (key/value)
schema_migrations      (applied migration versions)
```

Design intent: the **original text is preserved** as version 1 and never updated in place. Every saved change creates a new version row (FR-003, FR-007). Restoring an old version appends a new version with `source = 'restore'` (FR-059, DEC-029) rather than moving `current_version_id` backwards, so history stays append-only.

Circular reference handling: `documents.current_version_id` may only be set after the version row exists, so creation is always: (1) insert the document with `NULL`, (2) insert version 1, (3) update `current_version_id`, all inside one transaction. `ON DELETE SET NULL` prevents a deleted version from blocking cleanup (DEC-023).

## 3. Tables

### 3.1 `documents`

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY | |
| `title` | TEXT | NOT NULL, length 1 to 200 | |
| `current_version_id` | INTEGER | NULL, FK → `document_versions(id)` **ON DELETE SET NULL** | Set after the first version is created (DEC-023) |
| `created_at` | TEXT | NOT NULL | |
| `updated_at` | TEXT | NOT NULL | |

### 3.2 `document_versions`

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY | |
| `document_id` | INTEGER | NOT NULL, FK → `documents(id)` ON DELETE CASCADE | |
| `version_number` | INTEGER | NOT NULL, ≥ 1, UNIQUE with `document_id` | 1 is the original |
| `content` | TEXT | NOT NULL | Full text of this version |
| `word_count` | INTEGER | NOT NULL | Stored to avoid recomputing for lists |
| `source` | TEXT | NOT NULL, CHECK in (`original`,`edit`,`accepted_suggestions`,`import`,`restore`) | How it was created |
| `created_at` | TEXT | NOT NULL | |

Storage note: storing full text per version is simple and safe. Cost: disk grows with versions. At typical sizes (under 100 KB per version) this is acceptable on a 512 GB SSD; a version cap or diff storage may be considered later (OD-7).

### 3.3 `analysis_runs` (optional cache; COULD)

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY | |
| `version_id` | INTEGER | NOT NULL, FK → `document_versions(id)` ON DELETE CASCADE | |
| `analyzer_version` | TEXT | NOT NULL | Cache invalidated when rules change |
| `result_json` | TEXT | NOT NULL | Statistics, readability, findings |
| `created_at` | TEXT | NOT NULL | |

Caching is justified only if benchmarks show analysis is slow enough to matter (PERFORMANCE_REQUIREMENTS.md section 6). If not needed, this table is not created.

### 3.4 `protected_terms`

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | INTEGER | PRIMARY KEY | |
| `term` | TEXT | NOT NULL, UNIQUE (case-insensitive via `COLLATE NOCASE`), length 1 to 100 | |
| `created_at` | TEXT | NOT NULL | |

### 3.5 `settings`

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `key` | TEXT | PRIMARY KEY | Must be in the allowed key list |
| `value` | TEXT | NOT NULL | JSON-encoded value |
| `updated_at` | TEXT | NOT NULL | |

Initial allowed keys (proposed): `debounce_ms`, `rewrite_strength`, `tone_mode`, `theme`, `max_versions_per_document`.

### 3.6 `schema_migrations`

| Column | Type | Constraints |
|---|---|---|
| `version` | INTEGER | PRIMARY KEY |
| `name` | TEXT | NOT NULL |
| `applied_at` | TEXT | NOT NULL |

## 4. Indexes

| Index | Table (columns) | Reason |
|---|---|---|
| `ux_versions_doc_num` (UNIQUE) | `document_versions(document_id, version_number)` | Integrity and fast version lookup |
| `ix_versions_doc_created` | `document_versions(document_id, created_at)` | Version history listing |
| `ix_documents_updated` | `documents(updated_at DESC)` | Documents list sorted by recent |
| `ix_analysis_version` | `analysis_runs(version_id, analyzer_version)` | Cache lookup (only if table exists) |
| `ux_protected_term` (UNIQUE) | `protected_terms(term COLLATE NOCASE)` | Prevent duplicates |

Principle: add an index only for a query that exists. Verify with `EXPLAIN QUERY PLAN` during Phase 7 and record the result. Document title search (if added) is not indexed in v1.

## 5. Planned query patterns

| Use | Query shape | Efficiency note |
|---|---|---|
| List documents | `SELECT d.id, d.title, d.updated_at, v.word_count FROM documents d JOIN document_versions v ON v.id = d.current_version_id ORDER BY d.updated_at DESC LIMIT ? OFFSET ?` | Never select full `content` for lists; `word_count` lives on the version, not the document (DEC-022) |
| Search titles (COULD, FR-055) | Same query plus `WHERE d.title LIKE ? COLLATE NOCASE` | Unindexed scan; acceptable for a personal library; revisited if the list grows past ~5,000 documents |
| Open document | Select by `documents.id`, join `current_version_id` | Primary key lookups |
| Save version | Transaction: insert version, update `current_version_id` and `updated_at` | Atomic (NFR-006); see the creation order note in §2 |
| Restore version | Transaction: read version `n`, insert a new version with `source='restore'`, update `current_version_id` | Append-only (FR-059) |
| Version history | Select by `document_id` ordered by `version_number` | Uses unique index |
| Delete document | `DELETE FROM documents WHERE id = ?` (cascade) | Foreign keys on |

## 6. Integrity and safety

- Foreign keys enforced; deleting a document cascades to its versions and cached analyses.
- Writes happen inside transactions; failures roll back.
- A backup copy of the database file MUST be made before applying a migration (Phase 7 procedure; automated by FR-056).
- The database file contains user text in plain form. See SECURITY_PRIVACY.md section 5 regarding encryption (not in v1).
- Backups in `data/backups/` are full copies of the same plain-text data. They are excluded from version control and are **not** removed by "erase all data"; the UI must say so (FR-053).
- The "erase all data" action deletes rows and runs `VACUUM`; it does not delete the file itself without confirmation.

## 7. Migration process

1. Propose the change in DECISIONS.md and update this document.
2. Get human approval.
3. Add a numbered migration file (for example `0002_add_xyz.sql`).
4. Add a migration test: apply to an empty database and to a database seeded with sample data.
5. Never edit a migration that has been applied; add a new one.

## 8. Initial migration (planned)

`0001_initial` creates: `schema_migrations`, `documents`, `document_versions`, `protected_terms`, `settings`, and the indexes above. `analysis_runs` is deferred unless benchmarks justify it.

## 9. Open points

| ID | Question |
|---|---|
| OD-7 | Version cap per document, or full retention? |
| OD-9 | Should the SQLite file be inside the project directory (simple, portable) or in a user data folder such as `%LOCALAPPDATA%` (safer against accidental deletion/commit)? Proposed default: inside `data/`, excluded from version control. |
| OD-11 | Version restore was missing from this document's query patterns and from the API; both now exist (FR-059). Confirm the append-only restore model is accepted. |

## 10. Backup and recovery (v1 procedure)

| Situation | Procedure |
|---|---|
| Routine safety | "Create backup now" copies the file to `data/backups/<timestamp>.db` using the SQLite backup API (safe with WAL). Before every migration, a backup is automatic. |
| Accidental delete of one document | There is no undo for document deletion (editor undo/redo, FR-057, covers text edits only); the deletion prompt is the only guard. Documented honestly in the user guide. |
| Accidental delete of all data | `DELETE /api/v1/data` removes rows; restore the newest backup by closing the app and replacing `data/writenatural.db`. |
| Corrupt database | Close the app, move the corrupt file aside (never delete it), copy the newest backup into place, start the app, run `PRAGMA integrity_check`. |
| Disk full | Write paths return 503 `DATABASE_UNAVAILABLE`; the UI tells the user no data was saved. |
| Migration fails | Transaction rolls back; the pre-migration backup is left in place; the app refuses to start with a clear message rather than running on a half-migrated schema. |

Retention: backups are never deleted automatically. The user guide explains that backups contain the same private text and can be deleted manually.
