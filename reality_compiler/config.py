from __future__ import annotations
from pydantic import BaseModel, Field, field_validator, ConfigDict
import os

class GlitchonConfig(BaseModel):
    """Pydantic configuration for glitch detection logic."""
    glitch_threshold_kappa: float = Field(default=0.5, ge=0.0)
    ld_ambiguity_low: float = -10.0
    ld_ambiguity_high: float = 10.0
    eta_adjust_factor: float = 0.1
    eta_min: float = 0.01
    eta_max: float = 1.0

class RealityCompilerConfig(BaseModel):
    """Pydantic-validated configuration for the RealityCompiler manifold."""
    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)
    
    # Meta-Parameters (Scalar values for Determinator Coefficients)
    alpha_val: float = Field(default=0.1, ge=0.0, description="Kinetic: Cost of distinction (Δ)")
    beta_val: float = Field(default=0.5, ge=0.0, description="Potential: Recursive self-modeling (ℜ)")
    gamma_val: float = Field(default=0.8, ge=0.0, description="Stability: Truth-collapse pressure (𝒞)")
    theta_val: float = Field(default=1.0, ge=0.0, description="Gradient: Lacunon (Missing) coupling (Λ)")
    eta_val: float = Field(default=0.3, ge=0.0, description="Coupling: Curvature sensitivity (κ)")
    coherence_proxy: float = Field(default=100.0, gt=0.0)

    # Exotic Topological Constants (GTVL Primitives)
    spectral_dimension: float = Field(default=0.5, frozen=True, description="ds = 1/2 Ground State")
    logic_tax: int = Field(default=137, frozen=True, description="Energetic cost of 8th Cut resolution")
    maslov_index: float = Field(default=0.875, frozen=True, description="7/8 surviving flux index")
    z120_stabilizer_order: int = Field(default=120, frozen=True, description="Binary Icosahedral Group Order")
    lacunon_density: float = Field(default=1/43, description="Engine of Co-emergence")

    # Glitchon & Physics Constants (now nested)
    glitchon_config: GlitchonConfig = Field(default_factory=GlitchonConfig) # type: ignore
    bulk_size: int = Field(default=10)
    max_lagrangian_terms: int = Field(default=4)

    # Daemon & Resource Settings
    db_path: str = Field(default="data/reality_state.db")
    max_memory_anchors: int = Field(default=1000, gt=0)
    recursion_limit: int = Field(default=10, gt=0) # Max recursion depth for compiler
    random_seed: int = Field(default=42) # Seed for RNG
    daemon_poll_ms: int = Field(default=10, ge=5, le=500)

    @property
    def alpha(self) -> float: return self.alpha_val
    @property
    def beta(self) -> float: return self.beta_val
    @property
    def gamma(self) -> float: return self.gamma_val
    @property
    def theta(self) -> float: return self.theta_val
    @property
    def eta(self) -> float: return self.eta_val

    @field_validator("alpha_val", "beta_val", "gamma_val", "theta_val", "eta_val")
    @classmethod
    def ensure_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Physical meta-parameters must be non-negative.")
        return v

    @classmethod
    def load_from_env(cls) -> "RealityCompilerConfig":
        """Layering: Default -> Environment Overrides."""
        # Load default config first, then override with environment variables
        config = cls()
        config.db_path = os.environ.get("REALITY_DB_PATH", config.db_path)
        config.random_seed = int(os.environ.get("REALITY_SEED", str(config.random_seed)))
        return config

def get_32d_config() -> RealityCompilerConfig:
    """Returns the standard 32-dimensional system configuration."""
    return RealityCompilerConfig(
        alpha_val=0.05,
        beta_val=0.7,
        gamma_val=0.8,
        theta_val=1.0,
        eta_val=0.3,
        coherence_proxy=100.0,
        spectral_dimension=0.5,
        logic_tax=137,
        maslov_index=0.875,
        z120_stabilizer_order=120,
        lacunon_density=1/43,
        max_memory_anchors=3200,
        recursion_limit=10,
        random_seed=42,
        daemon_poll_ms=10,
    )