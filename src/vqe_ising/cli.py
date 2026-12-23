"""Command-line interface for running 1D Ising VQE benchmarks."""

from __future__ import annotations

import argparse

from vqe_ising.hamiltonian import build_ising_hamiltonian, exact_ground_state_energy
from vqe_ising.noise import evaluate_noisy_energy
from vqe_ising.plotting import plot_convergence
from vqe_ising.vqe import build_ansatz, run_vqe


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a Qiskit VQE benchmark on the 1D Transverse-Field Ising Model."
    )
    parser.add_argument("--qubits", type=int, default=4, help="Number of qubits (default: 4)")
    parser.add_argument("--j", type=float, default=1.0, help="ZZ coupling J (default: 1.0)")
    parser.add_argument("--h", type=float, default=1.0, help="Transverse field h (default: 1.0)")
    parser.add_argument("--reps", type=int, default=2, help="Ansatz repetitions (default: 2)")
    parser.add_argument(
        "--optimizer",
        type=str,
        default="COBYLA",
        choices=["COBYLA", "SLSQP", "Powell"],
        help="Classical optimizer (default: COBYLA)",
    )
    parser.add_argument("--maxiter", type=int, default=200, help="Max iterations (default: 200)")
    parser.add_argument("--noisy", action="store_true", help="Also evaluate under depolarizing noise")
    parser.add_argument("--plot", type=str, default=None, help="Output path for convergence plot")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    hamiltonian = build_ising_hamiltonian(
        num_qubits=args.qubits,
        j_coupling=args.j,
        h_field=args.h,
    )
    exact_energy = exact_ground_state_energy(hamiltonian)

    ansatz = build_ansatz(num_qubits=args.qubits, reps=args.reps)
    result = run_vqe(
        hamiltonian=hamiltonian,
        ansatz=ansatz,
        optimizer=args.optimizer,
        maxiter=args.maxiter,
    )

    rel_error = abs(result.optimal_energy - exact_energy) / abs(exact_energy) * 100.0

    print(f"System          : {args.qubits}-qubit 1D TFIM (J={args.j}, h={args.h})")
    print(f"Exact Energy    : {exact_energy:.6f}")
    print(f"VQE Energy      : {result.optimal_energy:.6f}")
    print(f"Relative Error  : {rel_error:.4f}%")
    print(f"Evaluations     : {result.num_evaluations}")

    noisy_energy = None
    if args.noisy:
        noisy_energy = evaluate_noisy_energy(
            hamiltonian=hamiltonian,
            ansatz=ansatz,
            params=result.optimal_params,
        )
        print(f"Noisy Aer Energy: {noisy_energy:.6f}")

    if args.plot:
        saved = plot_convergence(
            energy_history=result.energy_history,
            exact_energy=exact_energy,
            noisy_energy=noisy_energy,
            output_path=args.plot,
        )
        print(f"Plot saved to   : {saved}")


if __name__ == "__main__":
    main()
