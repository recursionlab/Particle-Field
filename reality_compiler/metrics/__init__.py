"""
ARC Metric & Verification Suite - Analytic Reality Closure measurement.

The system achieves ARC when:
1. All Jacobi Scars are renormalized (Birkhoff factorization converges)
2. Ghost residues form a complete basis for the torsion space
3. Adjoint functor isomorphism holds to machine precision
4. Modal logic fixpoint is reached (Löb contraction stabilizes)
5. Phase field coherence > 0.99 across all partitions
"""

from reality_compiler.metrics.arc import ARCComponent, ARCMetric, ARCScore

__all__ = ["ARCMetric", "ARCScore", "ARCComponent"]
