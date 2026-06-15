#!/usr/bin/env python3
"""
Quantum Teleportation Simulator
================================
Implements the Bennett et al. (1993) protocol for teleporting an
unknown quantum state via dual classical and EPR channels.

Author: Fernando May Fuentes (费尔南多)
Course: 工科量子力学 — Xia Tongsheng (夏同生), Beihang University
Class:  2025-2026-2-D021051020-1
Paper:  Bennett, Brassard, Crépeau, Jozsa, Peres, Wootters (PRL 1993)
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams.update({
    'font.family': 'serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'legend.fontsize': 9,
    'figure.dpi': 150,
})
import os
from itertools import product

# ============================================================
#  QUANTUM GATES
# ============================================================

I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
CNOT = np.array([[1,0,0,0],[0,1,0,0],[0,0,0,1],[0,0,1,0]], dtype=complex)

# ============================================================
#  STATE PREPARATION
# ============================================================

def qubit(alpha, beta):
    """Normalised single-qubit state alpha|0> + beta|1>."""
    n = np.sqrt(abs(alpha)**2 + abs(beta)**2)
    return np.array([alpha, beta], dtype=complex) / n

def bell_pair():
    """Create Bell state |Phi^+> = (|00> + |11>)/sqrt(2)."""
    state = np.zeros(4, dtype=complex)
    state[0] = 1.0 / np.sqrt(2)
    state[3] = 1.0 / np.sqrt(2)
    return state

def apply_gate(state, gate, qubits, n_qubits):
    """Apply a gate to specified qubits in an n-qubit system."""
    dim = 2 ** n_qubits
    op = np.eye(1, dtype=complex)
    for q in range(n_qubits):
        op = np.kron(op, gate if q in qubits else I)
    return op @ state

def tensor(*states):
    """Kronecker product of multiple state vectors."""
    result = np.array([1.0], dtype=complex)
    for s in states:
        result = np.kron(result, s)
    return result

# ============================================================
#  TELEPORTATION PROTOCOL
# ============================================================

def teleport(psi_in, noise_level=0.0):
    """
    Simulate quantum teleportation of state psi_in.

    Returns: (psi_out, measurement_bits, fidelity)
    - psi_out: reconstructed state at receiver
    - measurement_bits: two classical bits from Bell measurement [a, b]
    - fidelity: |<psi_in|psi_out>|^2
    """
    # System: qubit0 = input, qubit1 = Alice's EPR half, qubit2 = Bob's EPR half
    n = 3

    # Step 1: Create EPR pair between qubit1 and qubit2
    state = bell_pair()                         # |Phi^+>_12

    # Step 2: Tensor with input state
    state = tensor(psi_in, state)               # |psi>_0 ⊗ |Phi^+>_12

    # Step 3: Apply CNOT from qubit0 (control) to qubit1 (target)
    # CNOT on qubits 0,1 of 3-qubit system
    cnot_01 = np.kron(CNOT, I)                  # CNOT on first 2, identity on 3rd
    state = cnot_01 @ state

    # Step 4: Apply Hadamard on qubit0
    H_0 = np.kron(H, np.eye(4, dtype=complex))
    state = H_0 @ state

    # Step 5: Measure qubit0 and qubit1 (Bell measurement)
    probs = np.abs(state) ** 2
    meas_outcomes = [0, 1]                      # [qubit0_result, qubit1_result]
    # Get probability for each measurement outcome
    meas_probs = np.zeros(4)
    for a, b in product([0, 1], [0, 1]):
        idx = a * 4 + b * 2 + 0                 # qubit2 stays, measure 0,1
        meas_probs[a * 2 + b] = probs[idx] + probs[idx + 1]

    if np.random.random() < meas_probs[0]:
        m0, m1 = 0, 0
    elif np.random.random() < meas_probs[0] + meas_probs[1]:
        m0, m1 = 0, 1
    elif np.random.random() < meas_probs[0] + meas_probs[1] + meas_probs[2]:
        m0, m1 = 1, 0
    else:
        m0, m1 = 1, 1

    # Step 6: Apply recovery operations on qubit2 based on measurement
    # Project onto the measured outcome subspace
    # Collapse qubit2's state based on measurement (m0, m1)
    idx_base = m0 * 4 + m1 * 2
    psi_collapsed = state[idx_base:idx_base+2]
    psi_collapsed = psi_collapsed / (np.linalg.norm(psi_collapsed) + 1e-15)

    # Apply Pauli corrections
    if m1 == 1:
        psi_collapsed = X @ psi_collapsed
    if m0 == 1:
        psi_collapsed = Z @ psi_collapsed

    # Add noise (depolarizing channel: apply Pauli errors probabilistically)
    if noise_level > 0:
        # With probability noise_level, apply a random Pauli
        if np.random.random() < noise_level:
            r = np.random.random()
            if r < 1/3:
                psi_collapsed = X @ psi_collapsed
            elif r < 2/3:
                psi_collapsed = Y @ psi_collapsed
            else:
                psi_collapsed = Z @ psi_collapsed

    psi_out = psi_collapsed
    fidelity = abs(np.vdot(psi_in, psi_out))**2

    return psi_out, [m0, m1], fidelity


def run_batch(state_list, trials=1000, noise_level=0.0):
    """Run multiple teleportation trials and return statistics."""
    results = []
    for psi in state_list:
        fidelities = []
        for _ in range(trials):
            _, _, f = teleport(psi, noise_level)
            fidelities.append(f)
        results.append({
            'state': psi,
            'mean_fidelity': np.mean(fidelities),
            'std_fidelity': np.std(fidelities),
            'min_fidelity': np.min(fidelities),
        })
    return results

# ============================================================
#  VISUALISATION
# ============================================================

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures')

def plot_fidelity_vs_noise():
    """Plot teleportation fidelity vs noise level."""
    noise_levels = np.linspace(0, 0.5, 11)
    test_states = [
        qubit(1, 0),          # |0>
        qubit(0, 1),          # |1>
        qubit(1, 1),          # |+>
        qubit(1, 1j),         # |+i>
        qubit(np.sqrt(3)/2, 0.5),  # arbitrary
    ]
    labels = [r'$|0\rangle$', r'$|1\rangle$',
              r'$|+\rangle$', r'$|+i\rangle$', r'$|\psi\rangle$']
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

    plt.figure(figsize=(6, 4))
    for i, (psi, lbl, c) in enumerate(zip(test_states, labels, colors)):
        means = []
        for nl in noise_levels:
            res = run_batch([psi], trials=500, noise_level=nl)
            means.append(res[0]['mean_fidelity'])
        plt.plot(noise_levels, means, 'o-', color=c, label=lbl, markersize=4)

    plt.axhline(y=1/3, color='gray', ls='--', alpha=0.5,
                label=r'Classical bound ($1/3$)')
    plt.xlabel('Noise level (depolarising probability)')
    plt.ylabel('Average teleportation fidelity')
    plt.title('Quantum Teleportation Fidelity vs Noise')
    plt.legend(loc='lower left')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig1_fidelity_noise.pdf'))
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig1_fidelity_noise.png'), dpi=200)
    plt.close()
    print("  [fig1] Fidelity vs noise saved.")


def plot_fidelity_histogram():
    """Histogram of fidelities for an arbitrary state."""
    psi = qubit(np.sqrt(3)/2, 0.5)
    fidelities = []
    for _ in range(2000):
        _, _, f = teleport(psi, noise_level=0.02)
        fidelities.append(f)

    plt.figure(figsize=(6, 4))
    plt.hist(fidelities, bins=40, color='#1f77b4', edgecolor='white',
             alpha=0.8)
    plt.axvline(np.mean(fidelities), color='red', ls='--',
                label=f'Mean = {np.mean(fidelities):.4f}')
    plt.xlabel('Fidelity $|\\langle\\psi_{in}|\\psi_{out}\\rangle|^2$')
    plt.ylabel('Count (out of 2000)')
    plt.title('Teleportation Fidelity Distribution (2% noise)')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig2_fidelity_hist.pdf'))
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig2_fidelity_hist.png'), dpi=200)
    plt.close()
    print("  [fig2] Fidelity histogram saved.")


def plot_protocol_diagram():
    """Generate a schematic diagram of the teleportation protocol."""
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.set_xlim(-1, 10)
    ax.set_ylim(-1, 5)
    ax.axis('off')

    # Alice region
    ax.add_patch(plt.Rectangle((0, 1), 4.5, 3.5, fc='#e3f2fd',
                                ec='#1565c0', lw=2, alpha=0.6))
    ax.text(2.25, 4.2, 'Alice (Sender)', ha='center', fontweight='bold',
            fontsize=12, color='#1565c0')

    # Bob region
    ax.add_patch(plt.Rectangle((7.5, 1), 3, 3.5, fc='#e8f5e9',
                                ec='#2e7d32', lw=2, alpha=0.6))
    ax.text(9, 4.2, 'Bob (Receiver)', ha='center', fontweight='bold',
            fontsize=12, color='#2e7d32')

    # Input state
    ax.text(0.5, 3.5, r'$|\psi\rangle$', fontsize=14, color='red',
            fontweight='bold')

    # Qubit lines
    ax.plot([0.8, 2.8], [3.0, 3.0], 'k-', lw=2)   # qubit 0
    ax.plot([0.8, 2.8], [2.0, 2.0], 'k-', lw=2)   # qubit 1 (Alice's EPR)
    ax.plot([8.0, 9.5], [2.0, 2.0], 'k-', lw=2)   # qubit 2 (Bob's EPR)

    # CNOT
    ax.plot([1.5, 1.5], [2.0, 3.0], 'k-', lw=2)
    ax.plot(1.5, 3.0, 'o', ms=8, color='black')
    ax.plot(1.5, 2.0, 'o', ms=4, color='black')
    ax.text(1.5, 1.7, 'CNOT', ha='center', fontsize=9)

    # Hadamard
    ax.plot([2.2, 2.2], [2.8, 3.2], 'b-', lw=2)
    ax.text(2.2, 3.3, 'H', ha='center', fontsize=11, color='blue')

    # Bell measurement box
    ax.add_patch(plt.Rectangle((2.8, 1.8), 0.8, 1.6, fc='yellow',
                                ec='orange', lw=1.5, alpha=0.5))
    ax.text(3.2, 2.6, 'Bell\nMeas.', ha='center', fontsize=8,
            fontweight='bold')

    # Classical channel
    ax.annotate('', xy=(3.6, 2.0), xytext=(3.6, 2.0),
                arrowprops=dict(arrowstyle='->', color='red', lw=2))
    ax.plot([3.6, 7.8], [1.0, 1.0], 'r--', lw=2)
    ax.text(5.7, 0.6, 'Classical channel (2 bits)',
            ha='center', fontsize=9, color='red', style='italic')

    # Correction box on Bob's side
    ax.add_patch(plt.Rectangle((7.8, 1.5), 0.8, 1.0, fc='#c8e6c9',
                                ec='#2e7d32', lw=1.5, alpha=0.6))
    ax.text(8.2, 2.0, r'$X^{b}Z^{a}$', ha='center', fontsize=11,
            fontweight='bold', color='#2e7d32')

    # Output state
    ax.text(10.0, 3.0, r'$|\psi\rangle$', fontsize=14, color='red',
            fontweight='bold')

    # EPR source
    ax.plot([0.5, 2.0], [2.0, 2.0], 'g--', lw=1.5)
    ax.text(-0.3, 1.8, 'EPR\nSource', fontsize=8, color='green',
            fontweight='bold')

    # EPR pair visual
    ax.plot([0.3, 0.3], [3.5, 4.5], 'g-', lw=1)
    ax.text(0.3, 4.6, 'EPR', ha='center', fontsize=8, color='green')

    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig3_protocol.pdf'))
    plt.savefig(os.path.join(OUTPUT_DIR, 'fig3_protocol.png'), dpi=200)
    plt.close()
    print("  [fig3] Protocol diagram saved.")


def print_benchmark_table():
    """Print benchmark results for different states."""
    print("\n=== TELEPORTATION BENCHMARK (noise = 0%) ===")
    print(f"{'Input State':<20} {'Mean Fidelity':<15} {'Std Dev':<15} {'Min':<15}")
    print("-" * 65)
    test_states = [
        (qubit(1, 0), r'$|0\rangle$'),
        (qubit(0, 1), r'$|1\rangle$'),
        (qubit(1, 1), r'$|+\rangle$'),
        (qubit(1, -1), r'$|-\rangle$'),
        (qubit(1, 1j), r'$|+i\rangle$'),
        (qubit(np.sqrt(3)/2, 0.5), r'$|\psi\rangle$'),
    ]
    for psi, lbl in test_states:
        res = run_batch([psi], trials=2000, noise_level=0.0)
        r = res[0]
        print(f"{lbl:<20} {r['mean_fidelity']:<15.6f} {r['std_fidelity']:<15.6f} {r['min_fidelity']:<15.6f}")

    print("\n=== TELEPORTATION BENCHMARK (noise = 5%) ===")
    print(f"{'Input State':<20} {'Mean Fidelity':<15} {'Std Dev':<15} {'Min':<15}")
    print("-" * 65)
    for psi, lbl in test_states:
        res = run_batch([psi], trials=2000, noise_level=0.05)
        r = res[0]
        print(f"{lbl:<20} {r['mean_fidelity']:<15.6f} {r['std_fidelity']:<15.6f} {r['min_fidelity']:<15.6f}")

    print("\n=== NOISE SWEEP ===")
    print(f"{'Noise':<10} {'Mean Fidelity':<15} {'Std Dev':<15}")
    print("-" * 40)
    psi = qubit(np.sqrt(3)/2, 0.5)
    for nl in [0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]:
        res = run_batch([psi], trials=1000, noise_level=nl)
        r = res[0]
        print(f"{nl:<10.2f} {r['mean_fidelity']:<15.6f} {r['std_fidelity']:<15.6f}")


def main():
    print("=" * 60)
    print("  Quantum Teleportation Simulator")
    print("  Bennett, Brassard, Crépeau, Jozsa, Peres, Wootters (1993)")
    print("=" * 60)

    # ---- Verify protocol with a simple example ----
    print("\n[Protocol Verification]")
    psi_test = qubit(np.sqrt(3)/2, 0.5)
    print(f"  Input state: |psi> = {psi_test}")
    psi_out, bits, f = teleport(psi_test, noise_level=0.0)
    print(f"  Measurement bits: a={bits[0]}, b={bits[1]}")
    print(f"  Output state:    |psi'> = {psi_out}")
    print(f"  Fidelity:        {f:.8f}")
    print(f"  Teleportation:   {'SUCCESS' if f > 0.99 else 'FAILED'}")

    # ---- Batch benchmarks ----
    print_benchmark_table()

    # ---- Generate figures ----
    print("\n[Generating Figures]")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    plot_fidelity_vs_noise()
    plot_fidelity_histogram()
    plot_protocol_diagram()
    print("  All figures saved to figures/")

    # ---- Summary ----
    print("\n" + "=" * 60)
    print("  Summary")
    print("=" * 60)
    print("  - Perfect teleportation achieves F = 1.0 in ideal conditions")
    print("  - Below classical bound of 1/3 indicates failed teleportation")
    print("  - Protocol requires: 1 EPR pair + 2 classical bits")
    print("  - No-cloning theorem is preserved (original state destroyed)")
    print("=" * 60)
    print("  Simulation complete.\n")


if __name__ == '__main__':
    main()
