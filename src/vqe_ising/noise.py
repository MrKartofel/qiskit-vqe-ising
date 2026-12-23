"""NISQ noise modeling and noisy expectation evaluation with Qiskit Aer."""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import SparsePauliOp
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error
from qiskit_aer.primitives import EstimatorV2 as AerEstimator


def build_depolarizing_noise_model(
    p_1q: float = 0.001,
    p_2q: float = 0.01,
) -> NoiseModel:
    """Create a depolarizing noise model for 1-qubit and 2-qubit gates."""
    noise_model = NoiseModel()
    error_1q = depolarizing_error(p_1q, 1)
    error_2q = depolarizing_error(p_2q, 2)

    noise_model.add_all_qubit_quantum_error(error_1q, ["rx", "ry", "rz", "h", "sx", "x"])
    noise_model.add_all_qubit_quantum_error(error_2q, ["cx", "cz"])
    return noise_model


def evaluate_noisy_energy(
    hamiltonian: SparsePauliOp,
    ansatz: QuantumCircuit,
    params: np.ndarray,
    p_1q: float = 0.001,
    p_2q: float = 0.01,
    shots: int = 4096,
    seed: int = 42,
) -> float:
    """Evaluate <psi(params)|H|psi(params)> under a depolarizing noise model."""
    noise_model = build_depolarizing_noise_model(p_1q=p_1q, p_2q=p_2q)
    backend = AerSimulator(noise_model=noise_model, seed_simulator=seed)
    transpiled_ansatz = transpile(ansatz, backend=backend, optimization_level=1)

    estimator = AerEstimator.from_backend(backend)
    estimator.options.default_shots = shots

    pub = (transpiled_ansatz, [hamiltonian], [params])
    result = estimator.run([pub]).result()
    return float(result[0].data.evs[0])
