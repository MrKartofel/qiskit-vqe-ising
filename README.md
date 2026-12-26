# qiskit-vqe-ising

Python/Qiskit implementation of the Variational Quantum Eigensolver (VQE) for the 1D Transverse-Field Ising Model (TFIM). It compares VQE ground-state energy estimates against exact diagonalization and measures the effect of a depolarizing noise model via `qiskit-aer`.

## Model

For $N$ spins with open boundary conditions:

$$H = -J \sum_{i=0}^{N-2} Z_i Z_{i+1} - h \sum_{i=0}^{N-1} X_i$$

where $J > 0$ is the nearest-neighbor coupling and $h$ is the transverse magnetic field. The goal is to approximate the ground-state energy $E_0 = \min_{|\psi\rangle} \langle \psi | H | \psi \rangle$.

## What's included

- Hamiltonian builder using Qiskit `SparsePauliOp` with an exact reference solver via `numpy.linalg.eigvalsh`.
- Configurable hardware-efficient ansatz (`RealAmplitudes` or `EfficientSU2`).
- Optimization loop with `scipy.optimize` (`COBYLA`, `SLSQP`, `Powell`) running on `StatevectorEstimator` (ideal) or `AerSimulator` (noisy).
- Depolarizing noise model on 1- and 2-qubit gates to observe energy shift with noise.
- Packaged with `pyproject.toml`, a small CLI (`vqe-ising`), `pytest` tests, and matplotlib plots.

## Structure

```text
qiskit-vqe-ising/
├── pyproject.toml
├── README.md
├── results/
├── src/vqe_ising/
│   ├── __init__.py
│   ├── hamiltonian.py
│   ├── vqe.py
│   ├── noise.py
│   ├── plotting.py
│   └── cli.py
└── tests/
    └── test_vqe.py
```

## Quick start

```bash
git clone https://github.com/MrKartofel/qiskit-vqe-ising.git
cd qiskit-vqe-ising
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest -v
```

Run a benchmark:

```bash
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --optimizer COBYLA --plot results/vqe_ideal.png
```

## Results (`N=4`, `J=1.0`, `h=1.0`)

| Run | Ansatz | Optimizer | Max iter | Energy ⟨H⟩ | Error vs exact | Evaluations |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Exact (`NumPy`) | — | — | — | `-4.7588` | — | — |
| VQE ideal (baseline) | `reps=2` | `COBYLA` | `200` | `~-4.49` | `~0.27` (`~5.7 %`) | `200` |
| VQE noisy (`AerSimulator`) | `reps=2` | `COBYLA` | `200` | `-4.2757` | `0.4831` (`10.2 %`) | `200` |
| VQE ideal (converged) | `reps=3` | `SLSQP` | `400` | `~-4.7588` | `≈ 0` | `~1,030` |

Moving from `reps=2` / `COBYLA` to `reps=3` / `SLSQP` closes the gap to the exact ground state, at the cost of roughly 5× more circuit evaluations due to finite-difference gradients. Under depolarizing noise, the estimated energy shifts upward (`-4.2757` vs `~-4.49`), which stays consistent with the variational principle.

### Convergence plots

```bash
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --plot results/vqe_ideal.png
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --noisy --plot results/vqe_noisy.png
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 3 --optimizer SLSQP --maxiter 400 --plot results/vqe_converged.png
```

![Ideal VQE baseline](results/vqe_ideal.png)
![Noisy VQE Aer](results/vqe_noisy.png)
![Converged VQE SLSQP](results/vqe_converged.png)

## Next ideas

- Compare with a basic error mitigation technique such as Zero-Noise Extrapolation (ZNE).
- Support periodic boundary conditions.
- Check transpiled circuit depth on a realistic IBM Quantum coupling map.
