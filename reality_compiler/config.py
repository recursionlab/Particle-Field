from __future__ import annotations

import os

from pydantic import BaseModel, ConfigDict, Field, ValidationInfo, field_validator, model_validator


class GlitchonConfig(BaseModel):
    """Pydantic configuration for glitch detection logic."""

    glitch_threshold_kappa: float = Field(default=0.5, ge=0.0)
    ld_ambiguity_low: float = -10.0
    ld_ambiguity_high: float = 10.0
    eta_adjust_factor: float = 0.1
    eta_min: float = 0.01
    eta_max: float = 1.0
    rerun_missing_std: float = 0.1
    max_recursion_depth: int = 5

    @field_validator("eta_adjust_factor")
    @classmethod
    def validate_eta_adjust_factor(cls, v: float) -> float:
        if v > 1.0:
            raise ValueError("eta_adjust_factor must be <= 1.0")
        return v

    @field_validator("eta_min", "eta_max")
    @classmethod
    def validate_eta_bounds(cls, v: float, info: ValidationInfo) -> float:
        if v < 0:
            raise ValueError("eta_min and eta_max must be >= 0")
        return v

    @model_validator(mode="after")
    def validate_eta_order(self) -> GlitchonConfig:
        if self.eta_min > self.eta_max:
            raise ValueError("eta_min must be <= eta_max")
        return self

    @field_validator("rerun_missing_std")
    @classmethod
    def validate_rerun_missing_std(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("rerun_missing_std must be > 0")
        return v

    @field_validator("max_recursion_depth")
    @classmethod
    def validate_max_recursion_depth(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("max_recursion_depth must be > 0")
        return v

    @model_validator(mode="after")
    def validate_ld_ambiguity_order(self) -> GlitchonConfig:
        if self.ld_ambiguity_low > self.ld_ambiguity_high:
            raise ValueError("ld_ambiguity_low must be <= ld_ambiguity_high")
        return self


class RealityCompilerConfig(BaseModel):
    """Pydantic-validated configuration for the RealityCompiler manifold."""

    model_config = ConfigDict(arbitrary_types_allowed=True, populate_by_name=True)

    # Meta-Parameters (Scalar values for Determinator Coefficients)
    alpha_val: float = Field(default=0.1, ge=0.0, description="Kinetic: Cost of distinction (Δ)")
    beta_val: float = Field(
        default=0.5, ge=0.0, description="Potential: Recursive self-modeling (ℜ)"
    )
    gamma_val: float = Field(
        default=0.8, ge=0.0, description="Stability: Truth-collapse pressure (𝒞)"
    )
    theta_val: float = Field(
        default=1.0, ge=0.0, description="Gradient: Lacunon (Missing) coupling (Λ)"
    )
    eta_val: float = Field(default=0.3, ge=0.0, description="Coupling: Curvature sensitivity (κ)")
    coherence_proxy: float = Field(default=100.0, gt=0.0)

    # Exotic Topological Constants (GTVL Primitives)
    spectral_dimension: float = Field(default=0.5, frozen=True, description="ds = 1/2 Ground State")
    logic_tax: int = Field(
        default=137, frozen=True, description="Energetic cost of 8th Cut resolution"
    )
    maslov_index: float = Field(default=0.875, frozen=True, description="7/8 surviving flux index")
    z120_stabilizer_order: int = Field(
        default=120, frozen=True, description="Binary Icosahedral Group Order"
    )
    lacunon_density: float = Field(default=1 / 43, description="Engine of Co-emergence")

    # Glitchon & Physics Constants (now nested)
    glitchon_config: GlitchonConfig = Field(default_factory=GlitchonConfig)
    bulk_size: int = Field(default=10)
    max_lagrangian_terms: int = Field(default=4)

    # Daemon & Resource Settings
    db_path: str = Field(default="data/reality_state.db")
    max_memory_anchors: int = Field(default=1000, gt=0)
    recursion_limit: int = Field(default=10, gt=0)  # Max recursion depth for compiler
    random_seed: int = Field(default=42)  # Seed for RNG
    daemon_poll_ms: int = Field(default=10, ge=5, le=500)

    # Autopoietic Thresholds
    v_arc_limit: float = Field(default=0.9156, description="Torsion limit for 32D manifold")
    satiety_threshold: float = Field(default=0.1, description="Trigger for digestive_cycle")

    @property
    def alpha(self) -> float:
        return self.alpha_val

    @property
    def beta(self) -> float:
        return self.beta_val

    @property
    def gamma(self) -> float:
        return self.gamma_val

    @property
    def theta(self) -> float:
        return self.theta_val

    @property
    def eta(self) -> float:
        return self.eta_val

    @field_validator("alpha_val", "beta_val", "gamma_val", "theta_val", "eta_val")
    @classmethod
    def ensure_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Physical meta-parameters must be non-negative.")
        return v

    @classmethod
    def load_from_env(cls) -> RealityCompilerConfig:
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
        lacunon_density=1 / 43,
        max_memory_anchors=3200,
        recursion_limit=10,
        random_seed=42,
        daemon_poll_ms=10,
    )
