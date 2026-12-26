# Variational Quantum Eigensolver (VQE) for the 1D Transverse-Field Ising Model

A modular Python & **Qiskit** implementation of the **Variational Quantum Eigensolver (VQE)** to estimate the ground-state energy of the 1D Transverse-Field Ising Model (TFIM), benchmarked against **exact diagonalization** and evaluated under **NISQ depolarizing noise** (`qiskit-aer`).

---

## Physics & Problem Statement

The 1D Transverse-Field Ising Model Hamiltonian for $N$ spins (qubits) with open boundary conditions is defined as:

$$H = -J \sum_{i=0}^{N-2} Z_i Z_{i+1} - h \sum_{i=0}^{N-1} X_i$$

where:
- $J > 0$ is the nearest-neighbor ferromagnetic coupling strength,
- $h$ is the transverse magnetic field strength,
- $Z_i, X_i$ are Pauli operators acting on qubit $i$.

Finding the ground-state energy $E_0 = \min_{|\psi\rangle} \langle \psi | H | \psi \rangle$ is a canonical benchmark for hybrid quantum-classical algorithms in the NISQ era.

---

## Key Features

- **Hamiltonian Construction (`SparsePauliOp`)**: Flexible builder for arbitrary chain lengths $N$, coupling $J$, and transverse field $h$, with exact diagonalization reference via `numpy.linalg.eigvalsh`.
- **Parameterized Quantum Circuit (Ansatz)**: Configurable hardware-efficient ansatz (`RealAmplitudes` or `EfficientSU2`) built with Qiskit.
- **Hybrid VQE Optimization**: Classical optimization loop (`COBYLA`, `SLSQP`, or `Powell` via `scipy.optimize`) coupled with Qiskit's `StatevectorEstimator` (ideal) and `AerSimulator` (noisy).
- **NISQ Noise Benchmarking**: Depolarizing error model on 1-qubit and 2-qubit gates to quantify energy estimation degradation as a function of noise rate and circuit depth.
- **Software Engineering Standards**: Typed Python package (`pyproject.toml`), CLI entry point, automated `pytest` test suite, and publication-ready convergence plots.

---

## Repository Structure

```text
qiskit-vqe-ising/
├── pyproject.toml              # Package metadata & dependencies
├── README.md                   # Project documentation
├── results/                    # Benchmark convergence plots
├── src/
│   └── vqe_ising/
│       ├── __init__.py
│       ├── hamiltonian.py      # 1D TFIM SparsePauliOp & exact diagonalization
│       ├── vqe.py              # Ansatz builder & VQE optimization loop
│       ├── noise.py            # Qiskit Aer depolarizing noise model & benchmark
│       ├── plotting.py         # Convergence & noise-impact visualization
│       └── cli.py              # Command-line interface
└── tests/
    └── test_vqe.py             # Unit tests (Hamiltonian, exact solver, VQE accuracy)
```

---

## Quick Start

### 1. Installation

```bash
git clone https://github.com/MrKartofel/qiskit-vqe-ising.git
cd qiskit-vqe-ising
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### 2. Run a VQE Benchmark

```bash
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --optimizer COBYLA --plot results/vqe_ideal.png
```

### 3. Run the Test Suite

```bash
pytest -v
```

---

## Benchmark Results — 1D Transverse-Field Ising Model (`N=4`, `J=1.0`, `h=1.0`)

| Run | Ansatz | Optimizer | Max Iter | Energy ⟨H⟩ | Error vs Exact | Eval. Cost |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Exact Diagonalization (`NumPy`) | — | — | — | `-4.7588` | — | — |
| VQE Ideal (baseline) | `reps=2` | `COBYLA` | `200` | `~-4.49` | `~0.27` (`~5.7 %`) | `200` |
| VQE Noisy (`AerSimulator`) | `reps=2` | `COBYLA` | `200` | `-4.2757` | `0.4831` (`10.2 %`) | `200` |
| VQE Ideal (converged) | `reps=3` | `SLSQP` | `400` | `~-4.7588` | `≈ 0` | `~1,030` |

### Key Takeaways

1. **Ansatz expressivity & optimizer choice matter:** Moving from `reps=2` / `COBYLA` to `reps=3` / `SLSQP` eliminates the residual error, at the cost of ~5× more circuit evaluations (finite-difference gradients).
2. **NISQ noise impact:** Depolarizing noise shifts the measured energy upward (`-4.2757` vs `~-4.49`), strictly respecting the variational principle and illustrating why error mitigation (e.g., ZNE) is essential on real hardware.

### Convergence Plots

```bash
# 1. Baseline (Ideal, COBYLA, reps=2)
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --plot results/vqe_ideal.png

# 2. Noisy Aer evaluation (Depolarizing noise, COBYLA, reps=2)
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --noisy --plot results/vqe_noisy.png

# 3. Converged (Ideal, SLSQP, reps=3, maxiter=400)
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 3 --optimizer SLSQP --maxiter 400 --plot results/vqe_converged.png
```

---

## Roadmap

- [ ] Add Zero-Noise Extrapolation (ZNE) error mitigation comparison.
- [ ] Extend to periodic boundary conditions and 2D Ising lattices.
- [ ] Benchmark transpiled circuit depth on realistic IBM Quantum backend coupling maps.
