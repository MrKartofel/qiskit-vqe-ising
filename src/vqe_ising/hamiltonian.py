"""Hamiltonian construction and exact diagonalization for the 1D TFIM."""

from __future__ import annotations

import numpy as np
from qiskit.quantum_info import SparsePauliOp


def build_ising_hamiltonian(
    num_qubits: int,
    j_coupling: float = 1.0,
    h_field: float = 1.0,
    periodic: bool = False,
) -> SparsePauliOp:
    """Build the 1D Transverse-Field Ising Model Hamiltonian.

    H = -J * sum(Z_i Z_{i+1}) - h * sum(X_i)

    Args:
        num_qubits: Number of spins (qubits) in the chain (>= 2).
        j_coupling: Nearest-neighbor ZZ coupling strength J.
        h_field: Transverse X magnetic field strength h.
        periodic: If True, apply periodic boundary conditions.

    Returns:
        Hamiltonian represented as a Qiskit SparsePauliOp.
    """
    if num_qubits < 2:
        raise ValueError("num_qubits must be at least 2.")

    pauli_terms: list[tuple[str, float]] = []

    # Nearest-neighbor ZZ interaction terms
    num_bonds = num_qubits if periodic else num_qubits - 1
    for i in range(num_bonds):
        j = (i + 1) % num_qubits
        chars = ["I"] * num_qubits
        chars[i] = "Z"
        chars[j] = "Z"
        pauli_terms.append(("".join(reversed(chars)), -j_coupling))

    # Transverse X field terms
    for i in range(num_qubits):
        chars = ["I"] * num_qubits
        chars[i] = "X"
        pauli_terms.append(("".join(reversed(chars)), -h_field))

    return SparsePauliOp.from_list(pauli_terms).simplify()


def exact_ground_state_energy(hamiltonian: SparsePauliOp) -> float:
    """Compute the exact ground-state energy via dense matrix diagonalization.

    Suitable for benchmarking small systems (up to ~12 qubits).
    """
    matrix = hamiltonian.to_matrix()
    eigenvalues = np.linalg.eigvalsh(matrix)
    return float(np.min(eigenvalues))
