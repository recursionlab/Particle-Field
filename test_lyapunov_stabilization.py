from unittest.mock import MagicMock

import numpy as np
import pytest

from reality_compiler.config import RealityCompilerConfig
from reality_compiler.operators.vitality import VitalityMonitor
from reality_compiler.pipeline import PipelineContext, SovereignGovernor


@pytest.mark.asyncio
async def test_lyapunov_stabilization_recalibration():
    """Verify that the SovereignGovernor detects instability and recalibrates damping."""
    # Mock dependencies
    vm = MagicMock(spec=VitalityMonitor)
    vm.get_current_vitality.return_value = {
        "cpu_load_percent": 10.0,
        "spectral_health": {"spectral_gap": 0.5},
        "phase": "STABLE",
    }
    stage = SovereignGovernor(vitality_monitor=vm)

    # Initialize context with a small reconstruction gap
    config = RealityCompilerConfig()
    ctx = MagicMock(spec=PipelineContext)
    ctx.config = config
    ctx.reconstruction_gap = 0.01  # Initial V = 0.00005
    ctx.gamma = 1.0
    ctx.eta = 0.5
    ctx.torsion_tensor.matrix = np.eye(2)
    ctx.result = {}

    # 1. First execution to seed history
    await stage.execute(ctx)
    assert ctx.result["Sovereign_Governor"]["lyapunov_status"] == "INITIALIZING"

    # 2. Stable execution: small gap increase
    ctx.reconstruction_gap = 0.0101
    await stage.execute(ctx)
    assert ctx.result["Sovereign_Governor"]["lyapunov_status"] == "STABLE"

    # 3. Unstable execution: massive gap increase
    # This simulates a "topological tear" or sudden loss of coherence
    original_gamma = ctx.gamma
    original_eta = ctx.eta

    # V_curr = 0.5 * (1.0^2) = 0.5. V_prev is negligible. dv ~ 0.5 > 1e-6
    ctx.reconstruction_gap = 1.0

    await stage.execute(ctx)

    # Verify recalibration logic (gamma increases, eta decreases)
    assert ctx.gamma > original_gamma
    assert ctx.eta < original_eta
    assert ctx.result["Sovereign_Governor"]["lyapunov_status"] == "UNSTABLE_RECALIBRATED"
