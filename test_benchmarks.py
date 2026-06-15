"""
Latency and throughput benchmarks for RealityCompiler.
"""

from __future__ import annotations

from reality_compiler import benchmark_compile


def test_compile_latency_regression_guard() -> None:
    """Compilation should remain responsive under repeated use."""
    result = benchmark_compile(iterations=3)

    assert result.iterations == 3
    assert result.mean_seconds > 0
    assert result.median_seconds >= 0
    assert result.p95_seconds >= result.median_seconds
    assert result.max_seconds <= 5.0
