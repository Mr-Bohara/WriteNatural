# PERFORMANCE REQUIREMENTS

Status: **Every `PT-*`/`PM-*` figure remains a PROPOSED TARGET.** Section 9 now holds one measured analysis baseline (2026-12-08); that baseline is the only verified data in this document. Do not quote a target as an achieved result.

## 1. Reference environment

| Item | Value |
|---|---|
| OS | Windows 11 |
| RAM | 8 GB total (assume about 3 to 4 GB free while a browser and other apps are open) |
| Storage | 512 GB SSD, more than 30 GB free |
| CPU | 12th Gen Intel(R) Core(TM) i5-1235U (recorded 2026-12-08; closes OQ-3's missing value) |
| Browser | Current Chrome or Edge |
| Network | Disabled during offline tests |

## 2. Design strategies

| Strategy | How it is applied |
|---|---|
| Lightweight processing | Rule-based, pure-Python algorithms; no large models in v1 |
| Lazy loading | Load word lists and rule data on first use, not at import; load optional features only when requested |
| Efficient SQLite | Parameterized queries; list queries avoid selecting full text; indexes only for real queries (DATABASE_SCHEMA.md) |
| Indexes | As in DATABASE_SCHEMA.md section 4 |
| Caching (only where beneficial) | Pre-compiled regular expressions and loaded rule data in memory. Analysis-result caching only if benchmarks show a need |
| Debounced analysis | Frontend waits (proposed 600 ms) after the last keystroke; in-flight request is cancelled when new input arrives |
| Chunk processing | Documents above 2,000 words are processed in paragraph-aligned chunks |
| Memory monitoring | Benchmark scripts record peak process memory; optional developer-only memory log |
| Processing time benchmarks | Fixed benchmark texts at 100, 1,000, 5,000, 20,000, and 50,000 words |
| Graceful errors | Timeouts and limits produce structured errors, never a frozen UI |
| Offline performance testing | All benchmarks repeated with the network disabled |

## 3. Proposed targets

Notation: p50/p95 are the median and 95th-percentile of at least 30 runs after a warm-up run.

### 3.1 Latency

| ID | Operation | Input | Proposed target | Why this number |
|---|---|---|---|---|
| PT-01 | Server cold start to health OK | n/a | ≤ 5 s | User waits for app launch |
| PT-02 | `POST /analyze` | 200 words | p95 ≤ 100 ms | Feels instant while typing |
| PT-03 | `POST /analyze` | 1,000 words | p95 ≤ 500 ms | Typical essay page |
| PT-04 | `POST /analyze` | 5,000 words | p95 ≤ 2 s | Long essay |
| PT-05 | `POST /analyze` | 50,000 words | ≤ 20 s, UI remains responsive | Upper limit; may be relaxed after measurement |
| PT-06 | `POST /rewrite` | 1,000 words | p95 ≤ 1 s | |
| PT-07 | `POST /compare` | 1,000 words | p95 ≤ 300 ms | |
| PT-08 | Save document version | 10,000 words | p95 ≤ 100 ms | |
| PT-09 | List 1,000 documents (page of 50) | n/a | p95 ≤ 50 ms | |
| PT-10 | UI input-to-keystroke response | typing in editor | No visible lag; main thread blocking tasks ≤ 50 ms | Analysis runs on the server, not the UI thread |

### 3.2 Memory

| ID | Condition | Proposed target |
|---|---|---|
| PM-01 | Server idle after start | ≤ 150 MB resident |
| PM-02 | During analysis of 1,000 words | ≤ 200 MB resident |
| PM-03 | During analysis of 50,000 words (chunked) | ≤ 400 MB resident |
| PM-04 | Memory after 100 consecutive analyses | No growth trend beyond 10% of PM-02 (leak check) |

### 3.3 Storage

| ID | Target |
|---|---|
| PS-01 | Installed application (excluding the virtual environment) ≤ 50 MB |
| PS-02 | Virtual environment ≤ 500 MB (to be measured after dependency choice) |
| PS-03 | 1,000 documents of 5,000 words with 5 versions each ≈ 1,000 × 5 × ~30 KB ≈ 150 MB (estimate; verify) |
| PS-04 | Backups (FR-056) grow without automatic deletion; the settings/about screen shows the current database size so the user can judge retention |

## 4. Limits

| Limit | Proposed value | Behavior on exceed |
|---|---|---|
| Max words per request | 50,000 | 413 `TEXT_TOO_LONG` |
| Max characters per request | 500,000 | 413 |
| Chunk size | 2,000 words | Internal; not user-visible |
| Request timeout | 60 s | 504 `TIMEOUT` with a clear message and log entry (DEC-024) |
| Findings returned per request | 2,000 | Remainder summarized as count |

## 5. Measurement methods

| What | Method (planned) | Tool |
|---|---|---|
| Endpoint latency | Script sends N requests, records wall-clock time, computes p50/p95 | Python standard library (`time.perf_counter`) |
| Core engine speed | Call engine functions directly on fixed texts | Same |
| Memory | Sample process resident memory before, during, after runs | Windows Task Manager (manual) or a small script; any added library must be justified (DEC process) |
| Frontend responsiveness | Browser developer tools Performance tab; check long tasks | Manual |
| Offline behavior | Disable network adapter; run full feature checklist and benchmarks | Manual |
| Regression | Compare to previous recorded results; flag degradation over 20% | Script and recorded table |
| Database operations | Time 1,000-version insert/read cycles on a temporary database; check `EXPLAIN QUERY PLAN` for list and history queries | Script in `benchmarks/` |
| Error recovery | Kill the server mid-save; confirm the database still opens, the last committed version is intact, and no partial row exists | Manual plus script |
| Startup | Time from launch to `GET /api/v1/health` returning 200, on a cold cache after reboot (PT-01) | Script plus manual timing |

Benchmark texts are synthetic and stored in `tests/fixtures/` or `benchmarks/` with a documented generation method so results are reproducible.

## 6. Caching policy

- Allowed by default: pre-compiled regular expressions; loaded rule/word data held in memory.
- Allowed only with benchmark evidence: analysis result cache (`analysis_runs`).
- Not allowed: caches with unbounded growth. Any in-memory cache needs a size limit.

## 7. Graceful degradation

- If memory use exceeds a configured soft limit, the server processes in smaller chunks.
- If analysis exceeds the timeout, the request fails with a clear message and the UI keeps the user's text.
- The editor never blocks on analysis.

## 8. Offline performance test procedure (Phase 8)

1. Complete setup while online (dependencies installed).
2. Disable Wi-Fi and Ethernet.
3. Start the server; run the full feature checklist.
4. Run benchmark suite; record results in section 9.
5. Confirm no failed network requests appear in the browser developer tools Network tab.

## 9. Verified results

| Date | Test ID | Environment (CPU/RAM) | Result | Meets target? |
|---|---|---|---|---|
| 2026-12-08 | `POST /analyze`, 1,000 words | i5-1235U / 7.7 GB / Python 3.13.15 | HTTP p50 15.2 ms, p95 36.8 ms, 10 runs, in-process `TestClient`, synthetic seed-20261208 text | Yes (PT-03 ≤ 500 ms) on this machine |
| 2026-12-08 | `POST /analyze`, 5,000 words | i5-1235U / 7.7 GB / Python 3.13.15 | HTTP p50 63.8 ms, p95 76.0 ms, 5 runs | Yes (PT-04 ≤ 2 s) on this machine |
| 2026-12-08 | `POST /analyze`, 50,000 words | i5-1235U / 7.7 GB / Python 3.13.15 | HTTP p50 622.4 ms, p95 623.4 ms, 3 runs; core p50 513.7 ms. Chunked at 2,000 words | Yes (PT-05 ≤ 20 s) on this machine |
| 2026-12-08 | 100-word analysis (PT-02 proxy) | i5-1235U / 7.7 GB / Python 3.13.15 | HTTP p95 10.7 ms, 10 runs | **PT-02 not measured at 200 words**; proxy only |
| 2026-12-08 | Peak allocation, 50,000 words | i5-1235U / 7.7 GB / Python 3.13.15 | 15.2 MB Python `tracemalloc` peak, 1 run | **PM-03 not verified**: resident memory was not measured |
| 2026-12-08 | Cold start (PT-01) | i5-1235U / 7.7 GB / Python 3.13.15 | not measured | No |

Full run counts, p50/p95 per size and the targets-versus-measurements table: `benchmarks/RESULTS.md`. Raw data: `benchmarks/results_baseline.json`. HTTP figures come from an in-process FastAPI `TestClient`, not a real socket or browser; build step 8 owns that end-to-end check.

Recording rules: every row needs the CPU model, RAM, Python version, input size, and the number of runs. A row without those fields is not evidence. Until a row exists, the corresponding `PT-*`/`PM-*` value is a **target**, never a result — including in the college demonstration.

## 10. Optional local AI model evaluation (future; not part of v1)

A local AI model may be considered only after the rule-based version is complete and only if all of the following are documented and approved:

1. Model name, size on disk, license.
2. Measured RAM use on the reference machine, including the browser running.
3. Measured latency for 200 and 1,000 words.
4. Offline operation confirmed.
5. Measured quality gain over the rule-based version on the regression dataset.
6. A fallback to the rule-based engine when the model is unavailable.
7. Human approval and an ARCHITECTURE.md update.

Given 8 GB RAM, a model that leaves too little memory for the OS and browser must be rejected.
