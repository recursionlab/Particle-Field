"""
Complex State Mapper - Projects real boundary field into complex plane for PT-symmetry.

Enables the use of PT-symmetry to rotate "glitch" instabilities into stable
unitary phases. The projection is based on semantic intensity gradients.
"""

import logging
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from reality_compiler.operator_meta import OperatorMeta
from reality_compiler.types import FieldArray

logger = logging.getLogger("reality_compiler.operators.complex_mapper")


@dataclass
class ComplexState:
    """Complex representation of the boundary field."""

    _meta = OperatorMeta(
        name="ComplexState",
        display_name="Complex State",
        domain="FieldArray",
        codomain="ComplexState",
        description="Complex representation of boundary field with real/imag parts, phase, magnitude, and PT-symmetry flag",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["complex_state", "complex_representation"],
        tags=["algebraic", "complex", "pt_symmetric", "state"],
        examples=["state = ComplexState(real=arr, imag=grad, phase=ph, mag=mag)"],
        mathematical_definition=None,
        stability_notes="PT-symmetric flag indicates stable unitary phase"
    )

    real_part: FieldArray
    imag_part: FieldArray
    phase: FieldArray
    magnitude: FieldArray
    pt_symmetric: bool = False


class ComplexStateMapper:
    """
    Maps real-valued boundary field into complex plane based on semantic
    intensity gradients. This enables PT-symmetry to rotate "glitch"
    instabilities into stable unitary phases.

    The projection uses the gradient of the field as the imaginary component,
    creating a natural PT-symmetric structure where:
    - Real part = original field (position)
    - Imag part = field gradient (momentum/semantic intensity)
    """

    _meta = OperatorMeta(
        name="ComplexStateMapper",
        display_name="Complex State Mapper",
        domain="FieldArray",
        codomain="ComplexState",
        description="Projects real boundary field into complex plane using semantic intensity gradients for PT-symmetry",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["complex_mapper", "pt_mapper", "complex_state_mapper"],
        tags=["algebraic", "complex", "pt_symmetric", "mapping", "glitch"],
        examples=["mapper = ComplexStateMapper(pt_threshold=1.0)", "state = mapper.project_to_complex(field)"],
        mathematical_definition=None,
        stability_notes="PT threshold 1.0; gradient becomes imaginary part for PT-symmetry"
    )

    def __init__(self, pt_threshold: float = 1.0):
        self.pt_threshold = pt_threshold

    def project_to_complex(self, field: FieldArray) -> ComplexState:
        """
        Project real field to complex plane using semantic intensity gradients.

        Args:
            field: Real-valued boundary field

        Returns:
            ComplexState with real/imag parts, phase, and magnitude
        """
        if len(field) == 0:
            return ComplexState(
                real_part=np.array([]),
                imag_part=np.array([]),
                phase=np.array([]),
                magnitude=np.array([]),
            )

        # Real part = original field
        real_part = field.astype(np.float64)

        # Imag part = gradient (semantic intensity/momentum)
        # Using central difference for gradient
        grad = np.gradient(field)
        if isinstance(grad, tuple):
            grad = grad[0]  # 1D case
        imag_part = grad.astype(np.float64)

        # Complex field
        complex_field = real_part + 1j * imag_part

        # Phase and magnitude
        phase = np.angle(complex_field)
        magnitude = np.abs(complex_field)

        # Check PT-symmetry: field should be invariant under P (parity) + T (time reversal)
        # P: x -> -x (spatial reflection)
        # T: i -> -i (complex conjugation)
        # PT-symmetric if field(-x) = conj(field(x))
        pt_symmetric = self.check_pt_symmetry(complex_field)

        return ComplexState(
            real_part=real_part,
            imag_part=imag_part,
            phase=phase,
            magnitude=magnitude,
            pt_symmetric=pt_symmetric,
        )

    def check_pt_symmetry(self, complex_field: NDArray[np.complex128]) -> bool:
        """
        Check if complex field satisfies PT-symmetry.

        PT-symmetry: field(-x) = conj(field(x))
        """
        if len(complex_field) < 2:
            return True

        # Parity: reverse the field
        parity_field = complex_field[::-1]
        # Time reversal: complex conjugate
        conj_field = np.conj(complex_field)

        # Check if they match within threshold
        diff = np.abs(parity_field - conj_field)
        return bool(np.max(diff) < self.pt_threshold)

    def apply_pt_rotation(self, complex_state: ComplexState, theta: float) -> ComplexState:
        """
        Apply PT-symmetric rotation to stabilize glitch instabilities.

        Rotates the complex field by angle theta in the complex plane,
        preserving PT-symmetry while moving instabilities to stable phases.
        """
        complex_field = complex_state.real_part + 1j * complex_state.imag_part

        # Rotation in complex plane
        rotated = complex_field * np.exp(1j * theta)

        return ComplexState(
            real_part=np.real(rotated),
            imag_part=np.imag(rotated),
            phase=np.angle(rotated),
            magnitude=np.abs(rotated),
            pt_symmetric=complex_state.pt_symmetric,
        )

    def extract_real_boundary(self, complex_state: ComplexState) -> FieldArray:
        """Extract real boundary field from complex state."""
        return complex_state.real_part


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(ComplexState._meta)
register_operator(ComplexStateMapper._meta)
