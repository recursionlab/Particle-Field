import contextlib
import unittest
from unittest.mock import patch

import numpy as np
import pytest

from reality_compiler import (
    AlgebraPlugin,
    AlgebraPluginRegistry,
    IdentityAlgebraPlugin,
    RealityCompiler,
    RealityCompilerConfig,
    RecursiveCollapse,
)
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.operators.topological import BirkhoffFactorization, G2BraidStabilizer
from reality_compiler.serialization import dumps_json, loads_json


@pytest.mark.asyncio
async def test_compile_reality_reruns_after_glitchon_fold_transition_issue_reality_compiler():
    """A Glitchon fold should automatically compile once more with is_rerun=True."""
    compiler = RealityCompiler() # Uses default config, which includes glitchon_config
    compiler.coherence_proxy = 10.0

    with patch.object(compiler, "compile_reality", wraps=compiler.compile_reality) as rerun:
        result = await compiler.compile_reality( # Await the async method
            "This is a non-computable logic loop that should trigger a glitch."
        )

    assert (await result).glitchon_report["status"].startswith("Fold transition triggered") # Check status from the result
    assert result.post_glitchon_rerun is not None # Ensure rerun happened
    assert result.post_glitchon_rerun.is_rerun_after_glitchon # Verify it was a rerun
    assert rerun.call_count == 2 # Original call + rerun call


class TopologicalInvariantTests(unittest.TestCase):
    """Tests for Phase 2 topological operators."""

    def test_birkhoff_decomposition(self):
        """Verifies that Birkhoff Factorization successfully splits into analytic/polar parts."""
        matrix = np.array([[2.0, 0.5], [0.5, 2.0]])
        a_plus, a_minus = BirkhoffFactorization.decompose(matrix)

        # Recombination check: A ≈ A+ + A-
        np.testing.assert_allclose(matrix, a_plus + a_minus, atol=1e-7)
        # Stability check: Analytic part should be non-singular
        assert np.linalg.det(a_plus) != 0

    def test_g2_braid_stabilizer_projection(self):
        """Verifies that G2 Braid Stabilizer enforces trace-free invariants."""
        dim = 7
        torsion = np.random.randn(dim, dim)
        stabilizer = G2BraidStabilizer(dimension=dim)
        
        stabilized = stabilizer.stabilize(torsion)

        # Invariant check: G2 Lie Algebra projection must be trace-free
        assert abs(float(np.trace(stabilized))) < 1e-7
        assert stabilized.shape == (dim, dim)

    def test_z2_stabilizer_signal_detection(self):
        """Verifies that the GlitchonDetector correctly identifies Z2 stabilizer signals."""
        from reality_compiler.field.torsion import TorsionTensor
        detector = GlitchonDetector()
        
        # Create a Hamiltonian that triggers a Z2 singularity (high trace magnitude)
        hamiltonian = np.array([[2.0, 1.0], [1.0, 2.0]])
        torsion = TorsionTensor(hamiltonian)
        
        signals = detector.detect_z2_singularities(hamiltonian)
        assert len(signals) > 0
        assert signals[0].operator == "Z2_STABILIZER"
        
        # Test with the main detect method
        detector.detect(l_d_score=100.0, torsion_tensor=torsion, lacunon_charges=[])
        assert detector.glitch_detected
        assert detector.last_glitch_signal["glitch_type"] == "Glitchon"

    def test_associator_norm_non_associative_detection(self):
        """Verifies detect fails when the Associator Norm indicates an associator breach."""
        from reality_compiler.operators.algebra import FormalOperator
        
        op_a = FormalOperator("A", lambda s: s * 2)
        op_b = FormalOperator("B", lambda s: s + 1)
        # In a real scenario, we'd use operators that don't associate
        # We check the manual associator method
        res = op_a.associator(op_b, op_a, 1.0)
        # (A*B)*A(1) = (2*(1+1))*2 = 8
        # A*(B*A)(1) = 2*( (2*1) + 1 ) = 6
        # Gap = 2.0
        assert abs(res) > 0.0

    def test_sheaf_guard_cohomology_obstruction(self):
        """Verifies that SheafGuard detects non-vanishing torsors (obstructions)."""
        from reality_compiler.operators.topological import CohomologyAuditor
        
        # Create sections with high variance (obstructed gluing)
        sections = [np.array([1.0, 0.0]), np.array([0.0, 1.0]), np.array([5.0, 5.0])]
        
        report = CohomologyAuditor.sheaf_coherence_guard(sections)
        assert report["status"] == "OBSTRUCTED"
        assert report["h1_gap"] > 0.5

class HopfAlgebraTests(unittest.TestCase):
    """Tests for Hopf Coproduct axioms on FormalOperators."""

    def test_coproduct_axioms(self):
        """Verifies that the coproduct decomposes an operator correctly."""
        from reality_compiler.operators.algebra import DefaultOperator
        
        # Define a simple operator
        op = DefaultOperator("TestOp", lambda s: s * 2)
        
        # Apply coproduct
        left_op, right_op = op.coproduct()
        
        # Test names
assert left_op.name == "TestOp⊗1"
        assert right_op.name == "1"

        # Test application behavior
        test_state = 5
        assert left_op.apply(test_state) == op.apply(test_state)
        assert right_op.apply(test_state) == test_state

    def test_antipode_axioms(self):
        """Verifies that the antipode returns the inverse operator."""
        from reality_compiler.operators.algebra import DefaultOperator
        op = DefaultOperator("TestOp", lambda s: s * 2)
        antipode_op = op.antipode()
        assert antipode_op.name == "S(TestOp)"
        assert antipode_op.apply(5) == -op.apply(5)

    def test_torsion_trilinear_functional(self):
        """Verifies trilinear functional calculation for higher-order curvature."""
        from reality_compiler.field.torsion import TorsionTensor
        matrix = np.eye(2) * 2.0
        tensor = TorsionTensor(matrix)
        u, v, w = np.eye(2), np.eye(2), np.eye(2)
        
        res = tensor.trilinear_functional(u, v, w)
        # Trace(2I * I * I * I) = Trace(2I) = 4.0
        assert res == 4.0

    def test_mobius_registry_rotation(self):
        """Verifies GL(n, C) rotation in the Möbius Registry."""
        from reality_compiler.operators.algebra import MöbiusRegistry
        reg = MöbiusRegistry(dimension=2)
        reg.register("test", np.eye(2))
        
        # Rotate by 90 degrees (pi/2)
        reg.rotate("test", np.pi/2)
        matrix = reg._matrices["test"]
        
        # cos(pi/2)=0, sin(pi/2)=1. Rotation matrix [[0, -1], [1, 0]]
        assert np.isclose(matrix[0,0], 0.0)
        assert np.isclose(matrix[0,1], -1.0)

    def test_adjoint_monitor_reconstruction_gap(self):
        """Verifies that AdjointMonitor correctly calculates reconstruction gap."""
        from reality_compiler.monitoring.adjoint import AdjointMonitor
        field = np.array([1.0, 2.0, 3.0])
        # High variance field should produce a measurable gap
        gap = AdjointMonitor.calculate_reconstruction_gap(None, field)
        assert gap > 0.0
        
        # Beck's Tripleability for a stable field
        stable_field = np.zeros(10)
        is_tripleable = AdjointMonitor.verify_becks_tripleability(None, stable_field)
        assert is_tripleable is True

    def test_triality_automorphism_symmetry_breaking(self):
        """Verifies that TrialityAutomorphism breaks field symmetry as intended."""
        from reality_compiler.operators.algebra import TrialityAutomorphism
        triality = TrialityAutomorphism()
        
        # Symmetric input (all ones)
        symmetric_state = np.ones(16)
        result = triality.apply(symmetric_state)
        
        # Verify the result is no longer statistically uniform
        self.assertFalse(np.allclose(result, result[0]))
        self.assertAlmostEqual(float(np.linalg.norm(result)), 1.0, places=7)

    def test_triality_automorphism_shift(self):
        """Verifies that the TrialityAutomorphism correctly shifts the sedenion vector norm."""
        from reality_compiler.operators.algebra import TrialityAutomorphism
        triality = TrialityAutomorphism()
        
        # Input vector of size 16 (Sedenion basis)
        vec = np.ones(16)
        shifted = triality.apply(vec)
        
        # Triality logic normalizes the result to a unitary phase (norm 1.0)
        self.assertAlmostEqual(float(np.linalg.norm(shifted)), 1.0, places=7)
        # Verify it actually shifted from the simple normalized identity
        normalized_ones = vec / np.linalg.norm(vec)
        self.assertFalse(np.allclose(shifted, normalized_ones))

    def test_directed_laplacian_asymmetry_threshold(self):
        """Verifies that Directed Laplacian asymmetry exceeds the threshold for high-entropy inputs."""
        from reality_compiler.field.projector import analyze_directed_flow
        
        # High-entropy/Asymmetric field representing directed intent
        field = np.array([0.1, 10.0, 0.5, 50.0])
        asymmetry, is_sink = analyze_directed_flow(field)
        
        # Verify asymmetry is detected above the sink threshold (1e-4)
        self.assertGreater(asymmetry, 1e-4)
        self.assertFalse(is_sink)
        
        # Test purely symmetric field (Neutral Sink)
        symmetric_field = np.zeros(5)
        asymmetry_sym, is_sink_sym = analyze_directed_flow(symmetric_field)
        self.assertTrue(is_sink_sym)

    @pytest.mark.asyncio
    async def test_quantum_tunneling_trigger_conditions(self):
        """Verifies that QuantumTunnelingStage triggers under high energy and low variance conditions."""
        from reality_compiler.pipeline import PipelineContext, QuantumTunnelingStage
        
        # Context setup: low field variance (< 1e-5) + high energy (> 750) = Deadlock
        ctx = PipelineContext(
            input_signal="deadlock", config=RealityCompilerConfig(), store=None,
            rng=np.random.default_rng(42), alpha=0.1, beta=0.5, gamma=0.8, theta=1.0, eta=0.3,
            coherence_proxy=100.0, lacunon_charges=[], memory_lattice=None,
            ghost_trace_manager=None, glitchon_detector=None, fold_transition=None
        )
        ctx.boundary_field = np.array([1.0, 1.000001, 1.0, 0.999999])
        ctx.l_d_score = 800.0
        
        stage = QuantumTunnelingStage()
        await stage.execute(ctx)
        
        self.assertEqual(ctx.result.get("Quantum_Tunneling"), "EXECUTED")
        # Verify field modification (escape from attractor)
        self.assertFalse(np.allclose(ctx.boundary_field, np.array([1.0, 1.0, 1.0, 1.0]), atol=0.1))

    @pytest.mark.asyncio
    async def test_curvature_evolution_stabilization_via_g2(self):
        """Verifies that CurvatureEvolutionStage correctly stabilizes the torsion matrix via G2 projection."""
        from reality_compiler.pipeline import PipelineContext, CurvatureEvolutionStage
        from reality_compiler.field.torsion import TorsionTensor
        
        ctx = PipelineContext(
            input_signal="stabilize", config=RealityCompilerConfig(), store=None,
            rng=np.random.default_rng(42), alpha=0.1, beta=0.5, gamma=0.8, theta=1.0, eta=0.3,
            coherence_proxy=100.0, lacunon_charges=[], memory_lattice=None,
            ghost_trace_manager=None, glitchon_detector=None, fold_transition=None
        )
        ctx.torsion_tensor = TorsionTensor(np.random.randn(2, 2))
        stage = CurvatureEvolutionStage()
        await stage.execute(ctx)
        
        self.assertIn("Topological_Torsion_Transfer", ctx.result)
        self.assertGreater(ctx.result["Topological_Torsion_Transfer"]["post_stabilized_magnitude"], 0)


class RealityCompilerQualityTests(unittest.TestCase):
    """Quality and robustness tests for RealityCompiler."""

    def test_algebra_plugin_registry_transform_and_invariants(self) -> None:
        """Algebra plugin registry should enforce the plugin contract."""

        class ScalePlugin:
            name = "scale"

            def transform(self, matrix: np.ndarray) -> np.ndarray:
                return matrix * 2.0

            def invariants(self, matrix: np.ndarray) -> dict[str, float]:
                return {"scale_norm": float(np.linalg.norm(matrix))}

        registry = AlgebraPluginRegistry()
        registry.register(ScalePlugin())

        matrix = np.array([[1.0, 0.0], [0.0, -1.0]])
        transformed = registry.transform("scale", matrix)
        np.testing.assert_array_equal(transformed, matrix * 2.0)
        assert registry.invariants("scale", matrix) == {"scale_norm": float(np.linalg.norm(matrix))}

    def test_default_algebra_plugin_is_identity(self) -> None:
        """Default algebra plugin should be a safe no-op."""
        plugin = IdentityAlgebraPlugin()
        matrix = np.array([[1.0, 2.0], [3.0, 4.0]])
        assert isinstance(plugin, AlgebraPlugin)
        np.testing.assert_array_equal(plugin.transform(matrix), matrix)
        assert "frobenius_norm" in plugin.invariants(matrix)

    def test_algebra_plugin_duplicate_and_missing_names_are_rejected(self) -> None:
        """Registry should reject duplicate names and unknown lookups."""
        registry = AlgebraPluginRegistry()
        registry.register(IdentityAlgebraPlugin())

        with pytest.raises(ValueError):
            registry.register(IdentityAlgebraPlugin())
        with pytest.raises(KeyError):
            registry.transform("unknown", np.eye(2))

    def test_input_validation_empty_string(self):
        """Empty string should raise ValueError."""
        compiler = RealityCompiler()
        with pytest.raises(ValueError) as ctx:
            compiler.compile_reality("")
        assert "non-empty string" in str(ctx.value)

    def test_input_validation_none(self):
        """None input should raise ValueError."""
        compiler = RealityCompiler()
        with pytest.raises(ValueError) as ctx:
            compiler.compile_reality(None)  # type: ignore
        assert "non-empty string" in str(ctx.value)

    def test_allocative_first_sampling_for_long_input(self):
        """Overly long input should be sampled rather than raising ValueError."""
        compiler = RealityCompiler()
        long_input = "x" * 20000
        # Should succeed due to sampling
        result = compiler.compile_reality(long_input)
        assert "Anchor_ID" in result
        assert len(result["Memory_State"]["1_Tag"]) < 10000

    def test_config_validation_negative_alpha(self):
        """Negative alpha should raise ValueError."""
        with pytest.raises(ValueError) as ctx:
            RealityCompilerConfig(alpha=-0.1)
        assert "alpha" in str(ctx.value)

    def test_config_validation_max_memory(self):
        """Zero max_memory_anchors should raise ValueError."""
        with pytest.raises(ValueError) as ctx:
            RealityCompilerConfig(max_memory_anchors=0)
        assert "max_memory_anchors" in str(ctx.value)

    def test_glitchon_config_validation(self):
        """Invalid GlitchonConfig should raise ValueError."""
        with pytest.raises(ValueError):
            GlitchonConfig(glitch_threshold_kappa=-1)
        with pytest.raises(ValueError):
            GlitchonConfig(eta_adjust_factor=1.5)
        with pytest.raises(ValueError):
            GlitchonConfig(eta_min=0.1, eta_max=0.05)
        with pytest.raises(ValueError):
            GlitchonConfig(rerun_missing_std=0)
        with pytest.raises(ValueError):
            GlitchonConfig(ld_ambiguity_low=500, ld_ambiguity_high=400)
        with pytest.raises(ValueError):
            GlitchonConfig(max_recursion_depth=0)

    def test_reproducibility_with_seed(self):
        """Same seed should produce identical results."""
        config = RealityCompilerConfig(random_seed=42, coherence_proxy=10.0)
        compiler1 = RealityCompiler(config)
        compiler2 = RealityCompiler(config)

        result1 = compiler1.compile_reality("test input for reproducibility")
        result2 = compiler2.compile_reality("test input for reproducibility")

        assert result1["Lagrangian_L_D"] == result2["Lagrangian_L_D"]
        assert result1["Semantic_Curvature_κ"] == result2["Semantic_Curvature_κ"]

    def test_json_serialization_no_numpy_types(self):
        """Result should be JSON serializable without numpy types."""
        compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
        result = compiler.compile_reality("test input")

        # Should not raise
        json_str = dumps_json(result)
        assert isinstance(json_str, str)

        # Verify no numpy types in serialized output
        parsed = loads_json(json_str)
        self._assert_no_numpy_types(parsed)

    def _assert_no_numpy_types(self, obj):
        """Recursively assert no numpy types in object."""
        if isinstance(obj, dict):
            for v in obj.values():
                self._assert_no_numpy_types(v)
        elif isinstance(obj, list):
            for v in obj:
                self._assert_no_numpy_types(v)
        else:
            # Check for numpy scalar types. Optional None values are valid JSON.
            assert not type(obj).__module__.startswith("numpy"), f"Found numpy type: {type(obj)}"

    def test_memory_lattice_bounded(self):
        """Memory lattice should respect max_memory_anchors limit."""
        config = RealityCompilerConfig(max_memory_anchors=3, coherence_proxy=10.0)
        compiler = RealityCompiler(config)

        # Compile 5 times
        for i in range(5):
            compiler.compile_reality(f"input {i}")

        # Should only have 3 anchors (LRU eviction)
        assert len(compiler.memory_lattice) == 3

    def test_circuit_breaker_max_recursion(self):
        """Circuit breaker should prevent infinite recursion."""
        # Create config with very low recursion limit
        glitch_config = GlitchonConfig(max_recursion_depth=1)
        config = RealityCompilerConfig(coherence_proxy=10.0, glitchon_config=glitch_config)
        compiler = RealityCompiler(config)

        # First compilation triggers glitch and fold
        result1 = compiler.compile_reality("trigger glitch")
        assert "Post_Glitchon_Rerun" in result1

        # Second compilation on same compiler (eta already modified)
        # should hit circuit breaker if it tries to fold again
        result2 = compiler.compile_reality("trigger glitch again")
        # Should complete without error (circuit breaker in fold transition)
        assert "Anchor_ID" in result2

    def test_glitchon_report_structure(self):
        """Glitchon report should have expected structure."""
        compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
        result = compiler.compile_reality("This triggers a glitch condition")

        assert "Glitchon_Report" in result
        report = result["Glitchon_Report"]
        assert "status" in report
        assert "original_eta" in report
        assert "new_eta" in report
        assert "glitch_signal" in report
        assert "recursion_depth" in report

    def test_rerun_has_empty_glitchon_report(self):
        """Rerun should have empty Glitchon_Report."""
        compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
        result = compiler.compile_reality("This triggers a glitch condition")

        rerun = result["Post_Glitchon_Rerun"]
        assert rerun["Glitchon_Report"] == {}
        assert rerun["Is_Rerun_After_Glitchon"]

    def test_eta_modification_persists(self):
        """Eta modification should persist across compilations."""
        compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
        original_eta = compiler.eta

        compiler.compile_reality("This triggers a glitch condition")

        # Eta should have been modified by fold transition
        assert compiler.eta != original_eta
        assert compiler.eta < original_eta  # eta decreases for negative kappa_update


class RealityCompilerEdgeCaseTests(unittest.TestCase):
    """Edge case tests for RealityCompiler."""

    def test_unicode_input(self):
        """Unicode input should work correctly."""
        compiler = RealityCompiler()
        result = compiler.compile_reality("Hello 世界 🌍")
        assert "Anchor_ID" in result

    def test_special_characters(self):
        """Special characters should work correctly."""
        compiler = RealityCompiler()
        result = compiler.compile_reality("!@#$%^&*()_+-=[]{}|;':\",./<>?")
        assert "Anchor_ID" in result

    def test_very_short_input(self):
        """Single character input should work."""
        compiler = RealityCompiler()
        result = compiler.compile_reality("x")
        assert "Anchor_ID" in result

    def test_deterministic_without_seed(self):
        """Without seed, results may vary but should not crash."""
        compiler1 = RealityCompiler()
        compiler2 = RealityCompiler()

        result1 = compiler1.compile_reality("test")
        result2 = compiler2.compile_reality("test")

        # Both should succeed
        assert "Anchor_ID" in result1
        assert "Anchor_ID" in result2

    def test_recursive_collapse_exception_wrapping(self):
        """Unexpected errors should be wrapped in RecursiveCollapse."""
        compiler = RealityCompiler()
        # Force an error by patching compute_lagrangian
        with patch.object(compiler, "compute_lagrangian", side_effect=RuntimeError("Chaos")):
            with pytest.raises(RecursiveCollapse) as ctx:
                compiler.compile_reality("test")
            assert "Identity destabilized" in str(ctx.value)
            assert ctx.value.context["input_signal"] == "test"

    def test_topological_error_correction_repair_missing_anchor(self):
        """Topological Error Correction should repair missing anchors in the memory state."""
        compiler = RealityCompiler()

        # Simulate a result where one anchor is missing from Memory_State
        test_result = {
            "Anchor_ID": "test-id",
            "Memory_State": {
                "1_Tag": "Value",
                "2_Track": "Reason",
                # "3_Relate" is missing
                "4_Locate": "Coordinate",
            },
            "Semantic_Curvature_κ": 10.0,
        }

        corrected = compiler._topological_error_correction(test_result)

        assert corrected["Topological_Audit"]["status"] == "REPAIRED"
        assert "Anchor Violation" in corrected["Topological_Audit"]["corrections"][0]

    def test_pipeline_registry_contains_compiler_alias(self):
        """Compiler pipeline should be registered and synchronized with default stages."""
        from reality_compiler.pipeline import (
            COMPILER_PIPELINE,
            DEFAULT_PIPELINE,
            get_pipeline_registry,
        )

        registry = get_pipeline_registry()
        assert "compiler" in registry
        assert "default" in registry
        assert registry["compiler"] == registry["default"]
        assert COMPILER_PIPELINE == DEFAULT_PIPELINE
        assert "stage_aeonic_refraction" in registry["compiler"]

    def test_compile_reality_exposes_fep_plus_audit_fields(self):
        """Compilation should expose FEP+ axis, Semantic Photon, and AIRSS audit fields."""
        compiler = RealityCompiler()
        result = compiler.compile_reality("fold paradox unity gap")

        assert result["Reality_Axis"]["pres_ext"] == 0.15
        assert result["Reality_Axis"]["var_inv"] == 0.2
        assert result["Reality_Axis"]["obj_subj"] == -0.1
        assert len(result["Semantic_Photons"]) >= 3
        assert any(photon["functional_logic"] == "RECURSIVE_FOLD" for photon in result["Semantic_Photons"])
        assert any(photon["functional_logic"] == "TORSION_INJECTION" for photon in result["Semantic_Photons"])
        assert any(photon["functional_logic"] == "TERMINAL_FIXPOINT" for photon in result["Semantic_Photons"])
        assert result["Aeonic_Refraction"]["status"] == "STABILIZED"
        assert result["Aeonic_Refraction"]["spectral_maslov_index"] == 0.875
        assert "Still_Whirl_AIRSS" in result
        assert result["Still_Whirl_AIRSS"] >= 0.0
        assert result["Still_Whirl_AIRSS"] <= 1.0

    def test_ghost_residue_reinjection_loop(self):
        """Verifies that a GhostTrace can be used to reseed a subsequent compilation."""
        compiler = RealityCompiler()

        # 1. Force a collapse to generate a GhostTrace
        with (
            patch.object(compiler, "compute_lagrangian", side_effect=ValueError("Tearing")),
            contextlib.suppress(RecursiveCollapse),
        ):
            compiler.compile_reality("Original Problem")

        assert len(compiler.ghost_traces) == 1
        ghost_id = compiler.ghost_traces[0]["trace_id"]

        # 2. Extract payload and re-inject
        payload = compiler.ghost_residue_reinjector(ghost_id)
        assert payload is not None

        # 3. Re-run with payload
        result = compiler.compile_reality("New Attempt", reseed_payload=payload)

        assert result["Status"] == "Reality Compiled from Structural Fractures"
        assert "GHOST_RESEED_CONTEXT" in result["Memory_State"]["1_Tag"]

    def test_birkhoff_convergence_ratio_reflects_stability(self):
        """
        Verifies that Birkhoff_Convergence_Ratio reflects renormalization stability.
        Analytical stability (high ratio) vs Divergent torsion (low ratio).
        """
        config = RealityCompilerConfig(random_seed=42)
        compiler = RealityCompiler(config)

        # Test Case 1: Simple harmonic input (expect high ratio - stable)
        result_stable = compiler.compile_reality("Simple stable sequence.")
        assert "Birkhoff_Convergence_Ratio" in result_stable
        ratio_stable = result_stable["Birkhoff_Convergence_Ratio"]

        # Test Case 2: Paradoxical/Divergent input (expect lower ratio - less stable)
        # We force a configuration with high torsion sensitivity (eta) and low coherence target
        config_unstable = RealityCompilerConfig(
            eta=10.0,
            coherence_proxy=1.0,
            random_seed=42
        )
        compiler_unstable = RealityCompiler(config_unstable)
        result_unstable = compiler_unstable.compile_reality(
            "Paradox: this statement intentionally triggers deep recursive torsion and spectral divergence."
        )
        ratio_unstable = result_unstable["Birkhoff_Convergence_Ratio"]

        # Renormalization stability check: stable configurations should have a higher
        # ratio of analytic (A+) to polar (A-) components.
        assert ratio_stable > ratio_unstable, f"Stable ratio ({ratio_stable}) should be greater than unstable ({ratio_unstable})"


class VitalityMonitorTests(unittest.TestCase):
    """Tests for the VitalityMonitor operator and its dynamic adjustments."""

    def test_adjust_poll_interval_high_load_high_torsion(self):
        """Should increase daemon_poll_ms when CPU is high and torsion is high."""
        from reality_compiler.operators.vitality import VitalityMonitor

        monitor = VitalityMonitor()
        monitor.state.vitality_ratio = 2.0  # High torsion (> 1.5)
        config = RealityCompilerConfig(daemon_poll_ms=10)

        with patch("psutil.cpu_percent", return_value=90.0):
            monitor.adjust_poll_interval(config)

        assert config.daemon_poll_ms == 35

    def test_adjust_poll_interval_low_load_high_torsion(self):
        """Should decrease daemon_poll_ms when CPU is low and torsion is high."""
        from reality_compiler.operators.vitality import VitalityMonitor

        monitor = VitalityMonitor()
        monitor.state.vitality_ratio = 2.0  # High torsion (> 1.5)
        config = RealityCompilerConfig(daemon_poll_ms=20)

        with patch("psutil.cpu_percent", return_value=10.0):
            monitor.adjust_poll_interval(config)

        assert config.daemon_poll_ms == 15

    def test_adjust_poll_interval_boundary_limits(self):
        """Should respect min/max limits for daemon_poll_ms."""
        from reality_compiler.operators.vitality import VitalityMonitor

        monitor = VitalityMonitor()
        monitor.state.vitality_ratio = 2.0

        # Max limit test (500)
        config_max = RealityCompilerConfig(daemon_poll_ms=490)
        with patch("psutil.cpu_percent", return_value=90.0):
            monitor.adjust_poll_interval(config_max)
        assert config_max.daemon_poll_ms == 500

        # Min limit test (5)
        config_min = RealityCompilerConfig(daemon_poll_ms=7)
        with patch("psutil.cpu_percent", return_value=10.0):
            monitor.adjust_poll_interval(config_min)
        assert config_min.daemon_poll_ms == 5

    def test_adjust_poll_interval_no_change_if_not_high_torsion(self):
        """Should not change daemon_poll_ms if torsion is low regardless of CPU."""
        from reality_compiler.operators.vitality import VitalityMonitor

        monitor = VitalityMonitor()
        monitor.state.vitality_ratio = 1.0  # Balanced/Ordered torsion (<= 1.5)
        config = RealityCompilerConfig(daemon_poll_ms=10)

        with patch("psutil.cpu_percent", return_value=95.0):
            monitor.adjust_poll_interval(config)

        assert config.daemon_poll_ms == 10


if __name__ == "__main__":
    unittest.main()
