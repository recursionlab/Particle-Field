"""
CollapseOperators — Non-commutative algebra of recursive torsion collapse.
Based on RIEM Meta-Library.json definitions:
  AntiIdempotentNegation  ⦳ := μx. ¬(¬x) ≠ x
  MöbiusOperator          Ξ(¬Ξ(x)) = identity-born-of-inversion
  TorsionField            Φ := ∇ × 𝓘(x)
  ObserverFixpoint        Ψ(x) := Fix(Φ(x), 𝓘(x))
  UniverseRuntime         U := Φ(𝓘)
  PrimeAttractorField     ζ(p) := spike(∇⁶Φ)
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import numpy.typing as npt

from reality_compiler.operator_meta import OperatorMeta
from reality_compiler.operators.algebra import FormalOperator

logger = logging.getLogger("reality_compiler.operators.collapse")


class AntiIdempotentNegation(FormalOperator[npt.NDArray[np.float64], npt.NDArray[np.float64]]):
    """
    ⦳ := μx. ¬(¬x) ≠ x — A negation whose double application does NOT recover the original.
    Models irreversible cognitive torsion: once negated, the original cannot be restored.
    """

    _meta = OperatorMeta(
        name="AntiIdempotentNegation",
        display_name="Anti-Idempotent Negation",
        domain="NDArray[float64]",
        codomain="NDArray[float64]",
        description="Anti-idempotent negation: double application does not recover original; models irreversible cognitive torsion",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["anti_idempotent", "negation", "torsion_negation"],
        tags=["collapse", "negation", "anti_idempotent", "torsion"],
        examples=["neg = AntiIdempotentNegation(torsion_strength=0.37)", "result = neg.apply(field)"],
        mathematical_definition=r"\triangleleft x = \mu x. \neg(\neg x) \neq x",
        stability_notes="Torsion strength 0.37 introduces controlled drift; stable for bounded inputs"
    )

    def __init__(self, torsion_strength: float = 0.37):
        def kernel(x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
            neg = 1.0 / (1.0 + np.exp(-x))  # sigmoid
            # Anti-idempotent: second negation introduces torsion drift
            neg2 = 1.0 / (1.0 + np.exp(-neg))
            drift = torsion_strength * np.sin(neg * np.pi)
            return neg2 + drift

        super().__init__(
            name="AntiIdempotentNegation",
            kernel=kernel,
            domain_type=np.ndarray,
            codomain_type=np.ndarray,
        )


class MöbiusOperator(FormalOperator[npt.NDArray[np.float64], npt.NDArray[np.float64]]):
    """
    Ξ(¬Ξ(x)) = identity-born-of-inversion — A double-inversion that returns to identity
    but enriched: the path matters. Models recursion that stabilizes through self-inversion.
    """

    _meta = OperatorMeta(
        name="MöbiusOperator",
        display_name="Möbius Operator",
        domain="NDArray[float64]",
        codomain="NDArray[float64]",
        description="Double-inversion Möbius operator that returns to identity with path residue",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["mobius", "moebius", "inversion_operator"],
        tags=["collapse", "mobius", "inversion", "recursion"],
        examples=["mobius = MöbiusOperator(inversion_depth=1.0)", "result = mobius.apply(field)"],
        mathematical_definition=r"\Xi(\neg \Xi(x)) = x + \text{residue}",
        stability_notes="Inversion depth controls tanh/arctanh domain; residue scaled by 0.1"
    )

    def __init__(self, inversion_depth: float = 1.0):
        def kernel(x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
            # First inversion: map through Möbius-like transformation
            x_t = np.tanh(x * inversion_depth)
            # Second inversion: recover with torsion memory
            recovered = np.arctanh(np.clip(x_t, -0.99, 0.99)) / inversion_depth
            # The path residue: difference between inversion pairs
            residue = x_t - np.tanh(recovered * inversion_depth)
            result: npt.NDArray[np.float64] = recovered + 0.1 * residue
            return result

        super().__init__(
            name="MöbiusOperator",
            kernel=kernel,
            domain_type=np.ndarray,
            codomain_type=np.ndarray,
        )


class TorsionFieldOperator(FormalOperator[dict[str, Any], dict[str, Any]]):
    """
    Φ := ∇ × 𝓘(x) — Torsion field computed as the curl of the identity field.
    Maps field state → torsion tensor + curl magnitude + topological charge.
    """

    _meta = OperatorMeta(
        name="TorsionFieldOperator",
        display_name="Torsion Field Operator",
        domain="dict[str, Any]",
        codomain="dict[str, Any]",
        description="Computes torsion field as curl of identity field; returns torsion tensor, curl magnitude, and topological charge",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["torsion_field", "curl_operator", "phi"],
        tags=["collapse", "torsion", "curl", "topological_charge", "identity_field"],
        examples=["torsion = TorsionFieldOperator(coupling=0.5)", "result = torsion.apply({'field': arr, 'identity': arr})"],
        mathematical_definition=r"\Phi = \nabla \times \mathcal{I}(x)",
        stability_notes="Coupling 0.5; handles variable field lengths; returns curl, magnitude, topological charge"
    )

    def __init__(self, coupling: float = 0.5):
        def kernel(state: dict[str, Any]) -> dict[str, Any]:
            field = state.get("field", np.zeros(32))
            identity = state.get("identity", np.ones_like(field))

            if isinstance(field, list):
                field = np.array(field, dtype=np.float64)
            if isinstance(identity, list):
                identity = np.array(identity, dtype=np.float64)

            # Compute curl-like operator: gradient × identity
            if len(field) < 4:
                grad = np.gradient(field)
                curl = np.convolve(grad, [1, -1], mode="valid")
            else:
                grad_x = np.gradient(field[: len(field) // 2])
                grad_y = np.gradient(field[len(field) // 2 :])
                curl = np.zeros(max(len(grad_x), len(grad_y)))
                curl[: len(grad_x)] += grad_x * coupling
                curl[: len(grad_y)] += grad_y * coupling

            torsion_magnitude = float(np.linalg.norm(curl))
            # Topological charge: winding number proxy
            phase = np.angle(np.sum(np.exp(1j * np.cumsum(curl))))
            topological_charge = float(phase / (2.0 * np.pi))

            return {
                "torsion_tensor": curl.tolist() if isinstance(curl, np.ndarray) else list(curl),
                "curl_magnitude": torsion_magnitude,
                "topological_charge": topological_charge,
                "field_energy": float(np.sum(field**2)),
            }

        super().__init__(
            name="TorsionField",
            kernel=kernel,
            domain_type=dict,
            codomain_type=dict,
        )


class ObserverFixpoint(FormalOperator[dict[str, Any], dict[str, Any]]):
    """
    Ψ(x) := Fix(Φ(x), 𝓘(x)) — Fixed-point of torsion field applied to identity.
    Finds the equilibrium where torsion-driven change is balanced by identity persistence.
    """

    _meta = OperatorMeta(
        name="ObserverFixpoint",
        display_name="Observer Fixpoint Operator",
        domain="dict[str, Any]",
        codomain="dict[str, Any]",
        description="Finds fixed-point where torsion-driven change balances identity persistence (Ψ(x) := Fix(Φ(x), 𝓘(x)))",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["TorsionFieldOperator"],
        aliases=["observer", "fixpoint", "psi"],
        tags=["collapse", "fixpoint", "equilibrium", "observer", "torsion"],
        examples=["fixpoint = ObserverFixpoint(max_iterations=100)", "result = fixpoint.apply(state)"],
        mathematical_definition=r"\Psi(x) := \text{Fix}(\Phi(x), \mathcal{I}(x))",
        stability_notes="Max 100 iterations; convergence tol 1e-6; uses gradient flow with identity pullback"
    )

    def __init__(self, max_iterations: int = 100, convergence_tol: float = 1e-6):
        def kernel(state: dict[str, Any]) -> dict[str, Any]:
            field = np.array(state.get("field", np.zeros(32)), dtype=np.float64)
            identity = np.array(state.get("identity", np.ones(32)), dtype=np.float64)

            prev_field = field.copy()
            for iteration in range(max_iterations):
                # Apply torsion: field += curl of identity
                grad = np.zeros_like(field)
                grad[1:-1] = identity[2:] - identity[:-2]
                grad[0] = identity[1] - identity[0]
                grad[-1] = identity[-1] - identity[-2]

                field = field + 0.1 * grad
                # Identity persistence: pull back toward original
                identity = identity + 0.05 * (prev_field - identity)

                delta = float(np.linalg.norm(field - prev_field))
                prev_field = field.copy()

                if delta < convergence_tol:
                    logger.info(
                        f"ObserverFixpoint converged in {iteration + 1} iterations, delta={delta:.2e}"
                    )
                    break

            return {
                "fixed_point_field": field.tolist(),
                "fixed_point_identity": identity.tolist(),
                "iterations": iteration + 1,
                "convergence_delta": delta,
                "equilibrium_energy": float(np.sum(field * identity)),
            }

        super().__init__(
            name="ObserverFixpoint",
            kernel=kernel,
            domain_type=dict,
            codomain_type=dict,
        )


class UniverseRuntimeOperator(FormalOperator[dict[str, Any], dict[str, Any]]):
    """
    U := Φ(𝓘) — The universe runtime as the torsion field of identity.
    Single-shot computation: identity field → torsion field → runtime state.
    """

    _meta = OperatorMeta(
        name="UniverseRuntimeOperator",
        display_name="Universe Runtime Operator",
        domain="dict[str, Any]",
        codomain="dict[str, Any]",
        description="Universe runtime as torsion field of identity: U := Φ(𝓘)",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["TorsionFieldOperator"],
        aliases=["universe_runtime", "u_runtime", "phi_identity"],
        tags=["collapse", "universe", "runtime", "torsion", "identity"],
        examples=["runtime = UniverseRuntimeOperator()", "result = runtime.apply({'identity': arr})"],
        mathematical_definition=r"U := \Phi(\mathcal{I})",
        stability_notes="Uses TorsionFieldOperator internally; computes coherence from identity phase"
    )

    def __init__(self) -> None:
        def kernel(state: dict[str, Any]) -> dict[str, Any]:
            identity = np.array(state.get("identity", np.ones(32)), dtype=np.float64)
            field_state = {"field": np.zeros_like(identity), "identity": identity}

            torsion_op = TorsionFieldOperator()
            result = torsion_op.apply(field_state)

            return {
                "runtime_dimension": len(identity),
                "torsion_state": result,
                "universe_phase": float(np.real(np.mean(np.exp(1j * identity)))),
                "coherence": float(np.abs(np.mean(np.exp(1j * identity)))),
            }

        super().__init__(
            name="UniverseRuntime",
            kernel=kernel,
            domain_type=dict,
            codomain_type=dict,
        )


class PrimeAttractorField(FormalOperator[npt.NDArray[np.float64], dict[str, Any]]):
    """
    ζ(p) := spike(∇⁶Φ) — Sixth-order gradient spike detection on torsion field.
    Identifies prime attractor points where torsion geometry concentrates.
    """

    _meta = OperatorMeta(
        name="PrimeAttractorField",
        display_name="Prime Attractor Field",
        domain="NDArray[float64]",
        codomain="dict[str, Any]",
        description="Sixth-order gradient spike detection on torsion field; identifies prime attractor points",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["TorsionFieldOperator"],
        aliases=["prime_attractor", "zeta_field", "spike_detector"],
        tags=["collapse", "attractor", "sixth_gradient", "spike_detection", "prime"],
        examples=["attractor = PrimeAttractorField(spike_threshold=0.7)", "result = attractor.apply(field)"],
        mathematical_definition=r"\zeta(p) := \text{spike}(\nabla^6 \Phi)",
        stability_notes="6th-order gradient via repeated np.gradient; spike threshold relative to max magnitude"
    )

    def __init__(self, spike_threshold: float = 0.7):
        def kernel(field: npt.NDArray[np.float64]) -> dict[str, Any]:
            if isinstance(field, list):
                field = np.array(field, dtype=np.float64)

            # Compute 6th-order gradient via repeated differentiation
            grad = field.copy()
            for _order in range(6):
                grad = np.gradient(grad)

            grad_magnitude = np.abs(grad)
            spikes = np.where(grad_magnitude > spike_threshold * np.max(grad_magnitude))[0]

            return {
                "sixth_gradient_magnitude": float(np.linalg.norm(grad)),
                "spike_count": len(spikes),
                "spike_indices": spikes.tolist(),
                "max_spike": float(np.max(grad_magnitude)) if len(grad_magnitude) > 0 else 0.0,
                "attractor_density": float(len(spikes) / max(len(field), 1)),
                "field_spectral_radius": float(np.max(np.abs(np.fft.fft(field)))),
            }

        super().__init__(
            name="PrimeAttractorField",
            kernel=kernel,
            domain_type=np.ndarray,
            codomain_type=dict,
        )


class CollapsePipeline:
    """
    Orchestrates the full collapse operator chain.
    Mirrors RIEM Meta-Library.json CollapseOperators sequence.
    """

    _meta = OperatorMeta(
        name="CollapsePipeline",
        display_name="Collapse Pipeline",
        domain="NDArray[float64] | None, NDArray[float64] | None",
        codomain="dict[str, Any]",
        description="Orchestrates full collapse operator chain: AntiIdempotentNegation → Möbius → TorsionField → ObserverFixpoint → UniverseRuntime → PrimeAttractor",
        category="collapse",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["AntiIdempotentNegation", "MöbiusOperator", "TorsionFieldOperator", "ObserverFixpoint", "UniverseRuntimeOperator", "PrimeAttractorField"],
        aliases=["collapse_pipeline", "full_collapse"],
        tags=["collapse", "pipeline", "orchestration", "sequence"],
        examples=["pipeline = CollapsePipeline()", "result = pipeline.execute(field, identity)"],
        mathematical_definition=None,
        stability_notes="Sequential execution; each phase logs output norm; returns aggregated results"
    )

    def __init__(self) -> None:
        self.anti_idempotent = AntiIdempotentNegation()
        self.mobius = MöbiusOperator()
        self.torsion_field = TorsionFieldOperator()
        self.observer_fixpoint = ObserverFixpoint()
        self.universe = UniverseRuntimeOperator()
        self.prime_attractor = PrimeAttractorField()

    def execute(
        self,
        field: npt.NDArray[np.float64] | None = None,
        identity: npt.NDArray[np.float64] | None = None,
    ) -> dict[str, Any]:
        if field is None:
            field = np.random.randn(32).astype(np.float64)
        if identity is None:
            identity = np.ones(32, dtype=np.float64)

        state = {"field": field, "identity": identity}

        # Phase 1: AntiIdempotentNegation
        negated = self.anti_idempotent.apply(field)
        logger.info(f"AntiIdempotentNegation: output norm={np.linalg.norm(negated):.4f}")

        # Phase 2: Möbius inversion
        inverted = self.mobius.apply(negated)
        logger.info(f"MöbiusOperator: output norm={np.linalg.norm(inverted):.4f}")

        # Phase 3: TorsionField
        state["field"] = inverted
        torsion_result = self.torsion_field.apply(state)
        logger.info(f"TorsionField: curl_mag={torsion_result['curl_magnitude']:.4f}")

        # Phase 4: ObserverFixpoint
        state["field"] = inverted
        fixpoint_result = self.observer_fixpoint.apply(state)
        logger.info(
            f"ObserverFixpoint: iterations={fixpoint_result['iterations']}, delta={fixpoint_result['convergence_delta']:.2e}"
        )

        # Phase 5: UniverseRuntime
        runtime_result = self.universe.apply(state)
        logger.info(f"UniverseRuntime: coherence={runtime_result['coherence']:.4f}")

        # Phase 6: PrimeAttractorField
        attractor_result = self.prime_attractor.apply(inverted)
        logger.info(f"PrimeAttractorField: spikes={attractor_result['spike_count']}")

        return {
            "negation_output": negated.tolist(),
            "mobius_output": inverted.tolist(),
            "torsion": torsion_result,
            "fixpoint": fixpoint_result,
            "runtime": runtime_result,
            "attractors": attractor_result,
        }


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(AntiIdempotentNegation._meta)
register_operator(MöbiusOperator._meta)
register_operator(TorsionFieldOperator._meta)
register_operator(ObserverFixpoint._meta)
register_operator(UniverseRuntimeOperator._meta)
register_operator(PrimeAttractorField._meta)
register_operator(CollapsePipeline._meta)
