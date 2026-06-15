# Quantum Teleportation: Bennett et al. (1993) — Simulation & Analysis

**Author:** Fernando May Fuentes (费尔南多)  
**Institution:** Beihang University (BUAA) — School of Information and Communication Engineering  
**Course:** 工科量子力学 (Quantum Mechanics for Engineering) — Xia Tongsheng (夏同生)  
**Class:** 2025-2026-2-D021051020-1  
**Paper:** C. H. Bennett, G. Brassard, C. Crépeau, R. Jozsa, A. Peres, W. K. Wootters — PRL 1993  
**Student ID:** LJ2502204  
**Email:** fmayf@buaa.edu.cn

## Overview

This repository contains a complete simulation study of the seminal **quantum teleportation protocol** proposed by Bennett, Brassard, Crépeau, Jozsa, Peres, and Wootters in 1993. The protocol demonstrates how an unknown quantum state can be transferred from a sender (Alice) to a receiver (Bob) using only:

1. A shared entangled (EPR) pair
2. Two classical bits of communication

The simulation implements the full three-qubit teleportation circuit and characterises fidelity under depolarising noise.

## Repository Structure

```
qtp_ieee_package/
├── qtp_simulator.py             # Python quantum teleportation simulator
├── qtp_ipc.c                    # C reference implementation
├── main.tex                     # IEEE paper (2-column, 10 references)
├── presentation.tex             # Beamer slides (16:9, 15+ slides)
├── figures/                     # Generated figures
│   ├── fig1_fidelity_noise.pdf  # Fidelity vs noise sweep
│   ├── fig2_fidelity_hist.pdf   # Fidelity distribution histogram
│   └── fig3_protocol.pdf        # Protocol schematic diagram
├── README.md                    # This file
└── *.pdf                        # Compiled outputs
```

## Key Results

### Perfect Teleportation (Noiseless)

| Input State | Mean Fidelity | Std Dev |
|:-----------:|:-----------:|:-------:|
| $\|0\rangle$ | 1.000000 | 0.000000 |
| $\|1\rangle$ | 1.000000 | 0.000000 |
| $\|+\rangle$ | 1.000000 | 0.000000 |
| $\|\psi\rangle$ | 1.000000 | 0.000000 |

### Fidelity vs Depolarising Noise

| Noise $p$ | Mean Fidelity |
|:---------:|:-----------:|
| 0.00 | 1.000000 |
| 0.05 | 0.949361 |
| 0.10 | 0.899573 |
| 0.20 | 0.800201 |
| 0.30 | 0.697895 |
| 0.50 | 0.502857 |

Classical bound: $F = 1/3$. Below this threshold, a classical strategy outperforms quantum teleportation.

## How to Run

### Python Simulator
```bash
# Run full simulation (generates figures + benchmark data)
python qtp_simulator.py
```

### C Reference Implementation (POSIX / Linux / macOS)
```bash
# Compile with GCC
gcc -o qtp_ipc qtp_ipc.c -lm

# Run the teleportation benchmark
./qtp_ipc
```

### LaTeX Compilation
```bash
# Compile paper
xelatex main.tex && xelatex main.tex

# Compile presentation
xelatex presentation.tex
```

### Full Pipeline
```bash
# Run simulation, generate figures, compile paper + presentation
python qtp_simulator.py
xelatex main.tex && xelatex main.tex
xelatex presentation.tex
```

## Dependencies

- **Python 3.8+** with numpy, matplotlib
- **C compiler** (gcc/clang) for the C reference implementation
- **LaTeX distribution** with xelatex, IEEEtran
- **Beamer** for presentation compilation

## References

1. C. H. Bennett, G. Brassard, C. Crépeau, R. Jozsa, A. Peres, and W. K. Wootters, "Teleporting an unknown quantum state via dual classical and Einstein-Podolsky-Rosen channels," *Phys. Rev. Lett.*, vol. 70, no. 13, pp. 1895–1899, 1993.
2. W. K. Wootters and W. H. Zurek, "A single quantum cannot be cloned," *Nature*, vol. 299, pp. 802–803, 1982.
3. M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*. Cambridge University Press, 2000.
4. A. K. Ekert, "Quantum cryptography based on Bell's theorem," *Phys. Rev. Lett.*, vol. 67, no. 6, pp. 661–663, 1991.
5. H. J. Kimble, "The quantum internet," *Nature*, vol. 453, pp. 1023–1030, 2008.

## License

Academic use. Published as course project for 工科量子力学 at Beihang University.
