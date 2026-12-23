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
vqe-ising --qubits 4 --j 1.0 --h 1.0 --reps 2 --optimizer COBYLA --plot results/convergence.png
```

### 3. Run the Test Suite

```bash
pytest -v
```

---

## Roadmap

- [ ] Add Zero-Noise Extrapolation (ZNE) error mitigation comparison.
- [ ] Extend to periodic boundary conditions and 2D Ising lattices.
- [ ] Benchmark transpiled circuit depth on realistic IBM Quantum backend coupling maps.
