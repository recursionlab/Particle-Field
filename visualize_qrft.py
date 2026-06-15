import os

import matplotlib.pyplot as plt

from reality_compiler.serialization import load_json


def visualize():
    # Use absolute path relative to script directory
    base_dir = os.path.dirname(os.path.abspath(__file__))
    state_path = os.path.join(base_dir, "qrft_mcp_state.json")

    if not os.path.exists(state_path):
        return

    state = load_json(state_path)

    history = state.get("history", [])
    if not history:
        return

    turns = [h["output"]["Turn"] for h in history]
    lagrangians = [h["output"]["Symbolic Lagrangian L_t"] for h in history]
    drifts = [h["output"]["ΔΨ meaning drift"] for h in history]
    depth_changes = [h["output"]["ΔΞ recursion-depth change"] for h in history]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # 1. Lagrangian Time Series
    ax1.plot(turns, lagrangians, marker="o", color="#8800ff", linewidth=2, markersize=8)
    ax1.fill_between(turns, lagrangians, alpha=0.1, color="#8800ff")
    ax1.set_title("Lagrangian Time Series ($L_t$ vs Turn)", fontsize=14)
    ax1.set_xlabel("Recursion Turn")
    ax1.set_ylabel("System 'Health' ($L_t$)")
    ax1.grid(True, linestyle="--", alpha=0.6)

    # 2. Phase Space (Drift vs Depth)
    scatter = ax2.scatter(
        drifts, depth_changes, c=turns, cmap="plasma", s=150, edgecolors="white", alpha=0.8
    )
    ax2.axhline(0, color="black", linewidth=0.8, alpha=0.5)
    ax2.axvline(0, color="black", linewidth=0.8, alpha=0.5)
    ax2.set_title(r"Phase Space ($\Delta\Psi$ vs $\Delta\Xi$)", fontsize=14)
    ax2.set_xlabel(r"Meaning Drift ($\Delta\Psi$)")
    ax2.set_ylabel(r"Depth Change ($\Delta\Xi$)")
    plt.colorbar(scatter, ax=ax2, label="Turn Progress")
    ax2.grid(True, linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    visualize()
