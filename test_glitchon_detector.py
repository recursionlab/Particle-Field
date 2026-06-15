import unittest
import numpy as np
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.field.torsion import TorsionTensor

class TestGlitchonDetectorSignals(unittest.TestCase):
    """Unit tests for Z2_STABILIZER and topological signal detection."""

    def test_z2_stabilizer_signal_detection(self):
        """Verifies that the GlitchonDetector correctly identifies Z2 stabilizer signals."""
        detector = GlitchonDetector()
        
        # Hamiltonian that triggers a Z2 singularity based on detector.py heuristics.
        # Resultant vector is derived from Hamiltonian trace components.
        # Identity matrix ensures norm > 0.5 and non-trivial integer sum.
        hamiltonian = np.eye(2, dtype=complex)
        
        signals = detector.detect_z2_singularities(hamiltonian)
        
        self.assertTrue(len(signals) > 0)
        self.assertEqual(signals[0].operator, "Z2_STABILIZER")
        self.assertIn("witten_anomaly", signals[0].evidence)
        self.assertEqual(signals[0].kind, "Glitchon")

if __name__ == "__main__":
    unittest.main()