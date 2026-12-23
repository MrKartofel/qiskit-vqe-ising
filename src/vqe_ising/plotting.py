"""Visualization utilities for VQE convergence and benchmarks."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt


def plot_convergence(
    energy_history: list[float],
    exact_energy: float,
    noisy_energy: float | None = None,
    output_path: str | Path = "results/convergence.png",
) -> Path:
    """Plot VQE energy convergence against exact diagonalization."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4.8))
    iterations = range(1, len(energy_history) + 1)

    ax.plot(iterations, energy_history, label="VQE (Ideal Statevector)", linewidth=2.0)
    ax.axhline(
        exact_energy,
        color="black",
        linestyle="--",
        linewidth=1.5,
        label=f"Exact Ground State ({exact_energy:.4f})",
    )

    if noisy_energy is not None:
        ax.axhline(
            noisy_energy,
            color="crimson",
            linestyle=":",
            linewidth=1.8,
            label=f"Noisy Aer Eval ({noisy_energy:.4f})",
        )

    ax.set_xlabel("Function Evaluation")
    ax.set_ylabel("Energy $\\langle H \\rangle$")
    ax.set_title("VQE Convergence — 1D Transverse-Field Ising Model")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
