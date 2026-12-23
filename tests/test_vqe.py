"""Unit tests for the 1D Transverse-Field Ising Model VQE package."""

import numpy as np
import pytest

from vqe_ising.hamiltonian import build_ising_hamiltonian, exact_ground_state_energy
from vqe_ising.vqe import build_ansatz, run_vqe


def test_hamiltonian_invalid_qubits() -> None:
    with pytest.raises(ValueError):
        build_ising_hamiltonian(num_qubits=1)


def test_exact_energy_zero_field() -> None:
    """For h=0, J=1 on N=3 open chain, ground state is |000> or |111> with E = -2.0."""
    ham = build_ising_hamiltonian(num_qubits=3, j_coupling=1.0, h_field=0.0)
    assert np.isclose(exact_ground_state_energy(ham), -2.0, atol=1e-10)


def test_vqe_converges_near_exact_ground_state() -> None:
    """VQE on a 3-qubit 1D TFIM should recover the exact ground state within 2%."""
    ham = build_ising_hamiltonian(num_qubits=3, j_coupling=1.0, h_field=1.0)
    exact = exact_ground_state_energy(ham)
    ansatz = build_ansatz(num_qubits=3, reps=2, ansatz_type="real_amplitudes")

    result = run_vqe(ham, ansatz, optimizer="COBYLA", maxiter=250, seed=42)
    rel_error = abs(result.optimal_energy - exact) / abs(exact)

    assert rel_error < 0.02, f"Relative error too high: {rel_error:.4%}"
    assert result.num_evaluations > 0
