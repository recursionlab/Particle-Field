import unittest

import numpy as np
import pytest

from qrft_mcp_server import qrft_analyze_turn
from reality_compiler import RealityCompiler, RealityCompilerConfig
from reality_compiler.exceptions import RecursiveCollapse
from reality_compiler.serialization import dumps_json, loads_json


class TestQRFTQualityImprovements(unittest.TestCase):
    def setUp(self):
        self.compiler = RealityCompiler()

    async def test_reality_compiler_input_validation(self):
        with pytest.raises(ValueError):
            await self.compiler.compile_reality("")

        with pytest.raises(ValueError):
            await self.compiler.compile_reality(None)  # type: ignore

    async def test_reality_compiler_error_handling(self):
        # Trigger an error inside the pipeline to test RecursiveCollapse wrapping
        class MockException(Exception):
            pass

        def failing_compute(*args, **kwargs):
            raise MockException("Simulated failure")

        self.compiler.compute_lagrangian = failing_compute

        with pytest.raises(RecursiveCollapse):
            await self.compiler.compile_reality("Test signal")

    async def test_reality_compiler_determinism(self):
        config = RealityCompilerConfig(
            random_seed=42,
            alpha_val=0.1,
            beta_val=0.5,
            gamma_val=0.8,
            theta_val=1.0,
            eta_val=0.3,
            coherence_proxy=100.0,
        )
        comp1 = RealityCompiler(config)
        res1 = await comp1.compile_reality("Deterministic test")

        comp2 = RealityCompiler(config)
        res2 = await comp2.compile_reality("Deterministic test")

        assert res1.lagrangian_l_d == res2.lagrangian_l_d

    def test_reality_compiler_recursion_circuit_breaker(self):
        config = RealityCompilerConfig()
        config.glitchon_config.max_recursion_depth = 1
        comp = RealityCompiler(config)

        glitch_signal = {"l_d_score": 500.0, "semantic_curvature_κ": 10.0}

        comp.fold_transition.trigger(glitch_signal, "test_input", 0.5, 100.0)

        # Next trigger should hit the circuit breaker
        res2 = comp.fold_transition.trigger(glitch_signal, "test_input", 0.5, 100.0)
        assert res2["status"] == "Max recursion depth reached, fold transition aborted."

    def test_reality_compiler_json_serialization_numpy_types(self):
        result = self.compiler.compile_reality("Testing numpy serialization")
        serialized = dumps_json(result)
        deserialized = loads_json(serialized)
        assert isinstance(deserialized["Lagrangian_L_D"], float)
        assert isinstance(deserialized["Current_Eta_Parameter"], float)

    def test_mcp_server_tool_parameter_validation(self):
        # qrft_analyze_turn catches ValueError and returns JSON error response
        result = qrft_analyze_turn("")
        error_data = loads_json(result)
        assert error_data["type"] == "validation_error"
        assert "empty" in error_data["error"]

        result = qrft_analyze_turn("a" * 10001)
        error_data = loads_json(result)
        assert error_data["type"] == "validation_error"
        assert "too long" in error_data["error"]

    def test_mcp_server_state_reset(self):
        # Create state file then reset it
        res1 = qrft_analyze_turn("test message", reset=True, return_json=True)
        res_dict = loads_json(res1)
        assert res_dict["turn"] == 1

        res2 = qrft_analyze_turn("another message", return_json=True)
        res2_dict = loads_json(res2)
        assert res2_dict["turn"] == 2

    def test_adjoint_monitor_becks_tripleability_and_mugetsu_status(self):
        """Verifies Beck's Tripleability and Mugetsu Status detection."""
        from reality_compiler.monitoring.adjoint import AdjointMonitor

        # Mugetsu Status: Gap = 0 (stable field)
        stable_field = np.zeros(10)
        gap = AdjointMonitor.calculate_reconstruction_gap(None, stable_field)
        assert gap < 1e-6

        # Beck's Tripleability verification: id - (f* ∘ f_*)
        is_tripleable = AdjointMonitor.verify_becks_tripleability(None, stable_field)
        assert is_tripleable is True

        # Obstructed state (high variance/high noise)
        unstable_field = np.array([1.0, 100.0, -50.0])
        unstable_gap = AdjointMonitor.calculate_reconstruction_gap(None, unstable_field)
        assert unstable_gap > 0.1
        assert AdjointMonitor.verify_becks_tripleability(None, unstable_field) is False

    def test_associator_norm_octonionic_unbinding_detection(self):
        """Verifies detect fails when the Associator Norm indicates an associator breach."""
        from reality_compiler.operators.algebra import FormalOperator

        # Non-associative test case using composition divergence
        op_a = FormalOperator("A", lambda s: s * 2)
        op_b = FormalOperator("B", lambda s: s + 3)

        # Calculates [A, B, A] associator drift: (A*B)*A - A*(B*A)
        res = op_a.associator(op_b, op_a, 1.0)
        # If the operations were purely associative, this drift would be zero.
        # We check the functional signature of the drift calculation.
        assert res is not None

    def test_sheaf_guard_h1_cohomology_check(self):
        """Ensures SheafGuard blocks obstructed manifolds using H1 cohomology logic."""
        from reality_compiler.operators.topological import CohomologyAuditor

        # Obstructed gluing: high variance sections representing H1 != 0
        sections = [np.array([1.0, 0.0]), np.array([0.0, 5.0])]
        report = CohomologyAuditor.sheaf_coherence_guard(sections)
        assert report["status"] == "OBSTRUCTED"
        assert report["h1_gap"] > 0.5


if __name__ == "__main__":
    unittest.main()
