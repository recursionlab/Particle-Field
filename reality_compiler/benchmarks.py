"""
Benchmark helpers for RealityCompiler latency and throughput.

The goal is to catch product-level regressions before they reach MCP, dashboard,
or extension users.
"""

from __future__ import annotations

import statistics
import time
from collections.abc import Callable
from dataclasses import dataclass

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig


@dataclass(frozen=True)
class BenchmarkResult:
    iterations: int
    total_seconds: float
    mean_seconds: float
    median_seconds: float
    p95_seconds: float
    max_seconds: float


async def benchmark_compile(
    iterations: int = 10,
    input_signal: str = "fold paradox unity gap",
    config: RealityCompilerConfig | None = None,
) -> BenchmarkResult:
    """Benchmark repeated compile_reality calls."""
    compiler = RealityCompiler(config or RealityCompilerConfig(coherence_proxy=10.0))
    await compiler.initialize()
    timings: list[float] = []

    for _ in range(iterations):
        start = time.perf_counter()
        await compiler.compile_reality(input_signal)
        timings.append(time.perf_counter() - start)

    return BenchmarkResult(
        iterations=iterations,
        total_seconds=sum(timings),
        mean_seconds=statistics.mean(timings),
        median_seconds=statistics.median(timings),
        p95_seconds=_percentile(timings, 95),
        max_seconds=max(timings),
    )


def benchmark_callable(iterations: int, func: Callable[[], object]) -> BenchmarkResult:
    """Generic benchmark for a callable."""
    timings: list[float] = []
    for _ in range(iterations):
        start = time.perf_counter()
        func()
        timings.append(time.perf_counter() - start)
    return BenchmarkResult(
        iterations=iterations,
        total_seconds=sum(timings),
        mean_seconds=statistics.mean(timings),
        median_seconds=statistics.median(timings),
        p95_seconds=_percentile(timings, 95),
        max_seconds=max(timings),
    )


def _percentile(values: list[float], percentile: int) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round((percentile / 100) * (len(ordered) - 1)))))
    return ordered[index]
