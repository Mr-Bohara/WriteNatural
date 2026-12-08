# Benchmark results — analysis baseline

Date: 2026-12-08
Status: **MEASURED baseline.** Targets live in `PERFORMANCE_REQUIREMENTS.md` §3
and are not restated here as results. Raw JSON: `benchmarks/results_baseline.json`.

## 1. Environment

| Item | Value |
|---|---|
| CPU | 12th Gen Intel(R) Core(TM) i5-1235U |
| RAM | 7.7 GB usable (Windows reports 7.7 GB total) |
| OS | Windows 11 (10.0.26200) |
| Python | 3.13.15 (project `.venv`) |
| Input | Deterministic synthetic English text from `benchmark_analysis.py` (one paragraph, seed 20261208) |
| Method | `analyze_text` called directly; HTTP path through in-process FastAPI `TestClient` (`POST /api/v1/analyze`) |
| Warm-up | One uncounted run per size before timing |
| Timing | `time.perf_counter`, wall clock, milliseconds |

Run counts differ by size and are printed with every row. p95 is the
nearest-rank 95th percentile; for a 3-run row it is effectively the slowest
sample, not a statistical p95.

## 2. Measured numbers

| Target words | Actual words | Core p50 | Core p95 | Core runs | HTTP p50 | HTTP p95 | HTTP runs | Peak traced allocation | Findings returned |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 100 | 0.7 ms | 0.8 ms | 30 | 5.6 ms | 10.7 ms | 10 | 0.0 MB | 20 |
| 1,000 | 1,000 | 6.9 ms | 9.0 ms | 30 | 15.2 ms | 36.8 ms | 10 | 0.3 MB | 182 |
| 5,000 | 5,001 | 48.5 ms | 59.1 ms | 30 | 63.8 ms | 76.0 ms | 5 | 2.2 MB | 888 |
| 20,000 | 20,000 | 206.0 ms | 243.9 ms | 5 | 236.7 ms | 248.0 ms | 3 | 6.5 MB | 3,541 |
| 50,000 | 50,000 | 513.7 ms | 537.9 ms | 3 | 622.4 ms | 623.4 ms | 3 | 15.2 MB | 9,021 |

Note: 50,000-word input exceeds the configured 2,000-word chunk threshold, so
the core number includes chunk planning plus per-chunk tokenization. The
50,000-word core run still completes in well under one second on this machine.

## 3. Comparison with the proposed targets

| Target | Input | Proposed | Measured (HTTP) | Result |
|---|---|---|---|---|
| PT-02 | 200 words | p95 ≤ 100 ms | not measured at 200 words; 100-word p95 was 10.7 ms | **Not directly measured** |
| PT-03 | 1,000 words | p95 ≤ 500 ms | 36.8 ms | Pass on this machine |
| PT-04 | 5,000 words | p95 ≤ 2 s | 76.0 ms | Pass on this machine |
| PT-05 | 50,000 words | ≤ 20 s | 622.4 ms p50 / 623.4 ms p95 | Pass on this machine |
| PM-03 | analysis of 50,000 words | ≤ 400 MB resident | 15.2 MB traced Python allocation only | **RSS not measured** |

Caveats that keep these numbers honest:

- HTTP timings are in-process through `TestClient`; they exclude real socket,
  browser, and disk scheduling overhead. A browser-driven measurement belongs
  to build step 8.
- The synthetic text has no rare quoting/code patterns and produces repetitive
  wording, which makes the findings list large (9,021 findings at 50,000
  words). Real prose will usually produce fewer.
- `tracemalloc` measures Python allocations, not process resident memory; the
  PM-* targets are therefore still unverified.
- This is one machine and one day. Nothing here is a general guarantee.

## 4. How to reproduce

```bash
.venv/Scripts/python.exe benchmarks/benchmark_analysis.py
.venv/Scripts/python.exe benchmarks/benchmark_analysis.py --json benchmarks/results_baseline.json
```

The script defines sizes 100 / 1,000 / 5,000 / 20,000 / 50,000, the run counts,
the text generator (seed 20261208), and the percentile method, so a rerun is
comparable.
