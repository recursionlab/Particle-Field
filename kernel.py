import numpy as np

try:
    from sage.all import SimplicialComplex, Matrix, ZZ
    HAS_SAGE = True
except ImportError:
    HAS_SAGE = False

from halira_kernel.persistence import compute_barcodes
from halira_kernel.cocycle_generators import CohomologyGeneratorExtractor
from halira_kernel.torsion_transport import tau_from_barcode, loop_torsion, smith_normal_form_torsion
from halira_kernel.spectral_sequence import FilteredSpectralSequence

class HALIRAKernel:
    def __init__(self, point_cloud, max_edge_length=0.25, max_dim=1, prime=2, alpha=1.0, kappa=1.0):
        self.point_cloud = np.array(point_cloud)
        self.max_edge_length = max_edge_length
        self.max_dim = max_dim
        self.prime = prime
        self.alpha = alpha
        self.kappa = kappa

        self.barcodes = None
        self.generators = None
        self.filtration = None
        self.spectral_sequence = None
        self.tau_value = None

    def compute_persistence(self):
        """
        Compute persistent homology barcodes.
        """
        self.barcodes = compute_barcodes(self.point_cloud, maxdim=self.max_dim, thresh=self.max_edge_length)
        return self.barcodes

    def extract_h1_generators(self, min_persistence=0.0):
        """
        Extract H1 generators as minimal cycles.
        """
        extractor = CohomologyGeneratorExtractor(
            self.point_cloud, self.max_edge_length, self.max_dim, self.prime
        )
        self.generators = extractor.get_generators(min_persistence=min_persistence)
        return self.generators

    def compute_torsion_coupling(self):
        """
        Compute the torsion-persistence coupling functional (tau).
        Requires barcodes and loops from generators.
        """
        if self.barcodes is None or self.generators is None:
            raise ValueError("Barcodes and generators must be computed first.")
        
        # Extract H1 barcodes and corresponding loops
        h1_barcodes = self.barcodes['dgms'][1] # H1 barcodes
        h1_loops = [gen['loop'] for gen in self.generators if gen['loop']] # Loops from generators

        if not h1_barcodes or not h1_loops:
            self.tau_value = 0.0
            return 0.0

        # Ensure loops correspond to barcodes (simple mapping for now)
        # In a full implementation, loops would be directly associated with barcode intervals
        if len(h1_barcodes) != len(h1_loops):
            print("Warning: Number of H1 barcodes and loops do not match. Using a subset.")
            num_items = min(len(h1_barcodes), len(h1_loops))
            h1_barcodes = h1_barcodes[:num_items]
            h1_loops = h1_loops[:num_items]

        self.tau_value = tau_from_barcode(
            h1_barcodes, h1_loops, self.point_cloud, alpha=self.alpha, kappa=self.kappa
        )
        return self.tau_value

    def build_filtration(self, propositions, axioms):
        """
        Builds the contrarecursive filtration.
        This is a placeholder for a full implementation of ContrarecursiveFiltration.
        For now, it creates a dummy filtration.
        """
        # Dummy filtration for demonstration
        K0 = SimplicialComplex([[]]) # Empty complex
        K1 = SimplicialComplex([[0], [1]]) # Two points
        K2 = SimplicialComplex([[0,1], [1,2], [2,0]]) # A triangle
        
        self.filtration = [K0, K1, K2] # Example filtration
        return self.filtration

    def compute_spectral_sequence(self):
        """
        Compute the spectral sequence of the filtration.
        """
        if self.filtration is None:
            raise ValueError("Filtration must be built first.")
        
        self.spectral_sequence = FilteredSpectralSequence(self.filtration)
        self.spectral_sequence.compute_E0_page()
        self.spectral_sequence.compute_E1_page()
        self.spectral_sequence.detect_convergence() # Run until convergence
        
        return self.spectral_sequence.pages