"""Ansatz construction and hybrid VQE optimization loop."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import EfficientSU2, RealAmplitudes
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp
from scipy.optimize import minimize

AnsatzType = Literal["real_amplitudes", "efficient_su2"]


@dataclass
class VQEResult:
    """Container for VQE optimization outputs."""

    optimal_energy: float
    optimal_params: np.ndarray
    energy_history: list[float] = field(default_factory=list)
    num_evaluations: int = 0
    success: bool = False
    optimizer_message: str = ""


def build_ansatz(
    num_qubits: int,
    reps: int = 2,
    ansatz_type: AnsatzType = "real_amplitudes",
    entanglement: str = "linear",
) -> QuantumCircuit:
    """Build a hardware-efficient parameterized quantum circuit (ansatz)."""
    if ansatz_type == "real_amplitudes":
        ansatz = RealAmplitudes(
            num_qubits=num_qubits,
            reps=reps,
            entanglement=entanglement,
        )
    elif ansatz_type == "efficient_su2":
        ansatz = EfficientSU2(
            num_qubits=num_qubits,
            reps=reps,
            entanglement=entanglement,
        )
    else:
        raise ValueError(f"Unsupported ansatz_type: {ansatz_type}")

    return ansatz.decompose()


def run_vqe(
    hamiltonian: SparsePauliOp,
    ansatz: QuantumCircuit,
    optimizer: str = "COBYLA",
    maxiter: int = 200,
    seed: int = 42,
    estimator: object | None = None,
) -> VQEResult:
    """Run the Variational Quantum Eigensolver to estimate the ground-state energy.

    Args:
        hamiltonian: Target Hamiltonian as a SparsePauliOp.
        ansatz: Parameterized quantum circuit.
        optimizer: SciPy optimizer method (e.g., 'COBYLA', 'SLSQP', 'Powell').
        maxiter: Maximum number of classical optimizer iterations.
        seed: Random seed for reproducible initial parameters.
        estimator: Optional Qiskit EstimatorV2 primitive (defaults to StatevectorEstimator).

    Returns:
        VQEResult containing optimal energy, parameters, and convergence history.
    """
    est = estimator if estimator is not None else StatevectorEstimator()
    rng = np.random.default_rng(seed)
    initial_params = rng.uniform(0.0, 2.0 * np.pi, size=ansatz.num_parameters)

    history: list[float] = []

    def cost_function(params: np.ndarray) -> float:
        pub = (ansatz, [hamiltonian], [params])
        result = est.run([pub]).result()
        energy = float(result[0].data.evs[0])
        history.append(energy)
        return energy

    opt_result = minimize(
        cost_function,
        initial_params,
        method=optimizer,
        options={"maxiter": maxiter},
    )

    return VQEResult(
        optimal_energy=float(opt_result.fun),
        optimal_params=np.asarray(opt_result.x, dtype=float),
        energy_history=history,
        num_evaluations=len(history),
        success=bool(opt_result.success),
        optimizer_message=str(opt_result.message),
    )
