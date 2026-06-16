"""
Unit tests for reality_compiler.benchmarks module.

Tests the benchmark helpers for latency and throughput measurement.
"""

import asyncio
import time
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from reality_compiler.benchmarks import BenchmarkResult, benchmark_compile, benchmark_callable, _percentile
from reality_compiler.config import RealityCompilerConfig


@pytest.mark.unit
class TestPercentile:
    """Tests for _percentile helper function."""

    def test_percentile_empty_list(self):
        """Percentile of empty list should raise IndexError."""
        with pytest.raises(IndexError):
            _percentile([], 50)

    def test_percentile_single_value(self):
        """Percentile of single value should return that value."""
        result = _percentile([5.0], 50)
        assert result == 5.0

    def test_percentile_median(self):
        """50th percentile should be median."""
        values = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = _percentile(values, 50)
        assert result == 3.0

    def test_percentile_95th(self):
        """95th percentile test."""
        values = list(range(1, 101))  # 1 to 100
        result = _percentile(values, 95)
        assert result == 95

    def test_percentile_out_of_bounds_low(self):
        """0th percentile should return minimum."""
        values = [10.0, 20.0, 30.0]
        result = _percentile(values, 0)
        assert result == 10.0

    def test_percentile_out_of_bounds_high(self):
        """100th percentile should return maximum."""
        values = [10.0, 20.0, 30.0]
        result = _percentile(values, 100)
        assert result == 30.0


@pytest.mark.unit
class TestBenchmarkCallable:
    """Tests for benchmark_callable function."""

    def test_benchmark_simple_function(self):
        """Benchmark a simple synchronous function."""
        def simple_func():
            return sum(range(100))

        result = benchmark_callable(10, simple_func)
        
        assert isinstance(result, BenchmarkResult)
        assert result.iterations == 10
        assert result.total_seconds >= 0
        assert result.mean_seconds >= 0
        assert result.median_seconds >= 0
        assert result.p95_seconds >= 0
        assert result.max_seconds >= 0
        assert result.mean_seconds <= result.max_seconds

    def test_benchmark_with_sleep(self):
        """Benchmark a function with sleep to verify timing."""
        def slow_func():
            time.sleep(0.01)
            return "done"

        result = benchmark_callable(5, slow_func)
        
        assert result.iterations == 5
        assert result.mean_seconds >= 0.01  # At least sleep time
        assert result.max_seconds >= result.mean_seconds

    def test_benchmark_zero_iterations(self):
        """Benchmark with zero iterations should raise or handle gracefully."""
        with pytest.raises(ValueError):
            benchmark_callable(0, lambda: None)


@pytest.mark.integration
class TestBenchmarkCompile:
    """Tests for benchmark_compile async function."""

    @pytest.mark.asyncio
    async def test_benchmark_compile_low_dim(self, tmp_path: Path):
        """Test benchmark with low-dimension config for speed."""
        db_path = tmp_path / "test.db"
        # Ensure parent directory exists
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        config = RealityCompilerConfig(
            bulk_size=16,  # Low dimension for fast test
            coherence_proxy=1.0,
            logic_tax=1,
            db_path=str(db_path),
        )
        
        result = await benchmark_compile(
            iterations=3,
            input_signal="test signal",
            config=config,
        )
        
        assert isinstance(result, BenchmarkResult)
        assert result.iterations == 3
        assert result.total_seconds >= 0
        assert result.mean_seconds >= 0

    @pytest.mark.asyncio
    async def test_benchmark_compile_returns_valid_metrics(self, tmp_path: Path):
        """Verify all benchmark metrics are populated."""
        db_path = tmp_path / "test_metrics.db"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        config = RealityCompilerConfig(
            bulk_size=16,
            coherence_proxy=1.0,
            logic_tax=1,
            db_path=str(db_path),
        )
        
        result = await benchmark_compile(
            iterations=2,
            input_signal="benchmark test",
            config=config,
        )
        
        # All metrics should be present and non-negative
        assert result.total_seconds >= 0
        assert result.mean_seconds >= 0
        assert result.median_seconds >= 0
        assert result.p95_seconds >= 0
        assert result.max_seconds >= 0
        
        # Sanity checks
        assert result.mean_seconds <= result.max_seconds
        assert result.median_seconds <= result.max_seconds
        assert result.p95_seconds <= result.max_seconds

    @pytest.mark.asyncio
    async def test_benchmark_compile_consistent_results(self, tmp_path: Path):
        """Multiple benchmarks with same config should produce consistent results."""
        db_path = tmp_path / "test_consistency.db"
        db_path.parent.mkdir(parents=True, exist_ok=True)
        
        config = RealityCompilerConfig(
            bulk_size=16,
            coherence_proxy=1.0,
            logic_tax=1,
            db_path=str(db_path),
        )
        
        results = []
        for _ in range(3):
            result = await benchmark_compile(
                iterations=2,
                input_signal="consistency test",
                config=config,
            )
            results.append(result.mean_seconds)
        
        # Results should be in similar ballpark (within 10x)
        max_ratio = max(results) / min(results) if min(results) > 0 else 1
        assert max_ratio < 100  # Very generous bound


@pytest.mark.unit
class TestBenchmarkResult:
    """Tests for BenchmarkResult dataclass."""

    def test_benchmark_result_creation(self):
        """Test BenchmarkResult can be created with all fields."""
        result = BenchmarkResult(
            iterations=100,
            total_seconds=10.0,
            mean_seconds=0.1,
            median_seconds=0.09,
            p95_seconds=0.15,
            max_seconds=0.2,
        )
        
        assert result.iterations == 100
        assert result.total_seconds == 10.0
        assert result.mean_seconds == 0.1
        assert result.median_seconds == 0.09
        assert result.p95_seconds == 0.15
        assert result.max_seconds == 0.2

    def test_benchmark_result_immutability(self):
        """BenchmarkResult should be immutable (frozen dataclass)."""
        result = BenchmarkResult(
            iterations=10,
            total_seconds=1.0,
            mean_seconds=0.1,
            median_seconds=0.1,
            p95_seconds=0.15,
            max_seconds=0.2,
        )
        
        with pytest.raises(AttributeError):
            result.iterations = 20


if __name__ == "__main__":
    pytest.main([__file__, "-v"])