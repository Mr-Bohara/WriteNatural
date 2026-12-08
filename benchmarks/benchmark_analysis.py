"""Baseline analysis benchmark (PERFORMANCE_REQUIREMENTS.md sections 4-5).

Generates deterministic synthetic English text at 100, 1,000, 5,000, 20,000 and
50,000 words, then measures ``analyze_text`` and, for comparison, the in-process
``POST /api/v1/analyze`` path through FastAPI's TestClient.

Importantly, this is a *baseline*: the numbers printed here are measurements on
this machine, while PT-* values in PERFORMANCE_REQUIREMENTS.md stay targets.

Usage:
    .venv/Scripts/python.exe benchmarks/benchmark_analysis.py
    .venv/Scripts/python.exe benchmarks/benchmark_analysis.py --json results.json
"""

from __future__ import annotations

import argparse
import json
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.analysis_service import analyze_text  # noqa: E402

SIZES = (100, 1_000, 5_000, 20_000, 50_000)
# 30 runs follow the documented method for sizes that stay fast; the largest
# sizes use fewer runs to keep the benchmark under a few minutes. The run count
# is printed with every result so it is never implied to be 30.
RUNS = {100: 30, 1_000: 30, 5_000: 30, 20_000: 5, 50_000: 3}
HTTP_RUNS = {100: 10, 1_000: 10, 5_000: 5, 20_000: 3, 50_000: 3}

WORDS = (
    "the quick brown fox jumps over lazy dog writes clearer sentences students "
    "teacher library notebook morning evening project report summary paragraph "
    "analysis language English grammar structure vocabulary reading writing "
    "improve change sentence word text document local computer keyboard window "
    "coffee garden window street village river mountain forest weather winter "
    "spring summer autumn people friend family office meeting idea problem "
    "question answer reason example evidence result method purpose detail "
    "careful simple quiet strong useful common different important possible "
    "study learn practice remember explain describe compare measure record "
    "create build design test review edit publish share discuss decide choose"
).split()


def build_text(target_words: int, *, seed: int = 20261208) -> str:
    """Generate deterministic prose with no accidental adjacent duplicates."""
    rng = random.Random(seed)
    sentences: list[str] = []
    words_written = 0
    paragraph_sentences = 0

    while words_written < target_words:
        length = min(rng.randint(6, 22), max(3, target_words - words_written))
        sentence_words: list[str] = []
        previous = ""
        for _ in range(length):
            word = rng.choice(WORDS)
            if word == previous:
                word = rng.choice([candidate for candidate in WORDS if candidate != previous])
            sentence_words.append(word)
            previous = word
        sentence = " ".join(sentence_words)
        sentence = sentence[0].upper() + sentence[1:] + "."
        sentences.append(sentence)
        words_written += length
        paragraph_sentences += 1
        if paragraph_sentences >= rng.randint(4, 7):
            sentences.append("\n")
            paragraph_sentences = 0

    return " ".join(sentences).replace("\n ", "\n").replace(" \n", "\n")


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    index = min(len(ordered) - 1, max(0, round(fraction * (len(ordered) - 1))))
    return ordered[index]


def measure_core(text: str, runs: int) -> dict[str, float | int]:
    analyze_text(text)  # warm-up: imports and regex caches
    durations: list[float] = []
    for _ in range(runs):
        started = time.perf_counter()
        analyze_text(text)
        durations.append((time.perf_counter() - started) * 1000)
    return {
        "runs": runs,
        "p50_ms": round(statistics.median(durations), 1),
        "p95_ms": round(percentile(durations, 0.95), 1),
        "min_ms": round(min(durations), 1),
        "max_ms": round(max(durations), 1),
    }


def measure_peak_memory(text: str) -> float:
    tracemalloc.start()
    analyze_text(text)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return round(peak / (1024 * 1024), 1)


def measure_http(client, text: str, runs: int) -> dict[str, float | int]:
    payload = {"text": text}
    response = client.post("/api/v1/analyze", json=payload)
    response.raise_for_status()
    durations: list[float] = []
    for _ in range(runs):
        started = time.perf_counter()
        response = client.post("/api/v1/analyze", json=payload)
        response.raise_for_status()
        durations.append((time.perf_counter() - started) * 1000)
    return {
        "runs": runs,
        "p50_ms": round(statistics.median(durations), 1),
        "p95_ms": round(percentile(durations, 0.95), 1),
        "findings": len(response.json()["findings"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path, help="Write raw results as JSON.")
    args = parser.parse_args()

    from fastapi.testclient import TestClient

    from app.main import create_app

    client = TestClient(create_app(serve_frontend=False), base_url="http://127.0.0.1:8000")
    environment = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu": platform.processor() or platform.machine(),
        "machine": platform.machine(),
    }

    rows: list[dict[str, object]] = []
    for target in SIZES:
        text = build_text(target)
        actual_words = len(text.split())
        core = measure_core(text, RUNS[target])
        http = measure_http(client, text, HTTP_RUNS[target])
        peak = measure_peak_memory(text)
        row = {
            "target_words": target,
            "actual_words": actual_words,
            "core": core,
            "http": http,
            "peak_tracemalloc_mb": peak,
        }
        rows.append(row)
        print(
            f"{target:>6} words (actual {actual_words:>6}) | "
            f"core p50 {core['p50_ms']:>7.1f} ms p95 {core['p95_ms']:>7.1f} ms "
            f"({core['runs']} runs) | "
            f"http p50 {http['p50_ms']:>7.1f} ms p95 {http['p95_ms']:>7.1f} ms "
            f"({http['runs']} runs) | peak alloc {peak:>6.1f} MB | "
            f"findings {http['findings']}"
        )

    payload = {"environment": environment, "results": rows}
    print(json.dumps(environment, indent=2))
    if args.json:
        args.json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
