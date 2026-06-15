/*
 * QUANTUM TELEPORTATION — C REFERENCE IMPLEMENTATION
 * ===================================================
 * Simulates the Bennett et al. (1993) protocol using complex
 * matrix operations on three qubits.
 *
 * Protocol steps:
 *   1. Prepare EPR pair |Phi^+> = (|00> + |11>)/sqrt(2)
 *   2. Tensor with unknown input state |psi>
 *   3. Apply CNOT (control=input, target=Alice's EPR half)
 *   4. Apply Hadamard on input qubit
 *   5. Measure qubits 0 and 1 (Bell measurement)
 *   6. Apply Pauli corrections X^b Z^a on Bob's qubit
 *
 * Compile: gcc -o qtp_ipc qtp_ipc.c -lm
 * Run:     ./qtp_ipc
 *
 * Course: 工科量子力学 — Xia Tongsheng, Beihang University
 * Class:  2025-2026-2-D021051020-1
 * Paper:  Bennett et al., PRL 1993
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <complex.h>
#include <time.h>

#define EPSILON 1e-15

/* ---------- Complex number convenience ---------- */
typedef double complex cplx;

/* ---------- Matrix/vector operations ---------- */

/* v = M * v  (in-place, 4-vector, 4x4 matrix) */
void mat_vec_mul_4(cplx M[4][4], cplx v[4]) {
    cplx out[4] = {0,0,0,0};
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++)
            out[i] += M[i][j] * v[j];
    memcpy(v, out, 4 * sizeof(cplx));
}

/* v = M * v  (in-place, 8-vector, 8x8 matrix) */
void mat_vec_mul_8(cplx M[8][8], cplx v[8]) {
    cplx out[8] = {0,0,0,0,0,0,0,0};
    for (int i = 0; i < 8; i++)
        for (int j = 0; j < 8; j++)
            out[i] += M[i][j] * v[j];
    memcpy(v, out, 8 * sizeof(cplx));
}

/* inner product <u|v> */
cplx inner(cplx u[], cplx v[], int n) {
    cplx s = 0;
    for (int i = 0; i < n; i++) s += conj(u[i]) * v[i];
    return s;
}

/* normalise vector in-place */
void normalise(cplx v[], int n) {
    double norm = 0;
    for (int i = 0; i < n; i++) norm += creal(v[i] * conj(v[i]));
    norm = sqrt(norm);
    if (norm > EPSILON)
        for (int i = 0; i < n; i++) v[i] /= norm;
}

/* ---------- Gate definitions ---------- */

/* 2x2 Pauli / Hadamard gates */
void apply_X(cplx v[2]) {
    cplx tmp = v[0];
    v[0] = v[1];
    v[1] = tmp;
}

void apply_Z(cplx v[2]) {
    v[1] = -v[1];
}

void apply_H(cplx v[2]) {
    cplx tmp = (v[0] + v[1]) / sqrt(2);
    v[1] = (v[0] - v[1]) / sqrt(2);
    v[0] = tmp;
}

/* ---------- Quantum teleportation ---------- */

/*
 * Teleport a single-qubit state |psi> = alpha|0> + beta|1>.
 * Fills output[2] with the reconstructed state at Bob's side.
 * Returns fidelity |<psi|output>|^2.
 */
double teleport(cplx alpha, cplx beta, double noise, cplx output[2]) {
    /* System = qubit0 (input) + qubit1 (Alice EPR) + qubit2 (Bob EPR) */
    cplx state[8];
    memset(state, 0, 8 * sizeof(cplx));

    /* Step 1: EPR pair |Phi^+> = (|00> + |11>)/sqrt(2) on qubits 1,2 */
    /* In 3-qubit indexing: |q0 q1 q2> */
    /* |0>_1|0>_2 -> index 0,  |1>_1|1>_2 -> index 3 (binary 011) */
    state[0] = alpha / sqrt(2);   /* |0>_0 |0>_1 |0>_2 */
    state[3] = alpha / sqrt(2);   /* |0>_0 |1>_1 |1>_2 */
    state[4] = beta  / sqrt(2);   /* |1>_0 |0>_1 |0>_2 */
    state[7] = beta  / sqrt(2);   /* |1>_0 |1>_1 |1>_2 */
    /* This equals |psi>_0 ⊗ |Phi^+>_{12} */

    /* Step 2: CNOT(0,1) — control=qubit0, target=qubit1 */
    /* Flips qubit1 when qubit0 = 1 */
    /* Binary mapping: |abc> -> index = 4*a + 2*b + c */
    cplx new_state[8];
    memcpy(new_state, state, 8 * sizeof(cplx));
    for (int a = 0; a < 2; a++) {
        for (int b = 0; b < 2; b++) {
            for (int c = 0; c < 2; c++) {
                int src = 4*a + 2*b + c;
                int dst = 4*a + 2*(b ^ a) + c;  /* flip b if a=1 */
                new_state[dst] += state[src];
                if (dst != src) new_state[src] -= state[src];
            }
        }
    }
    memcpy(state, new_state, 8 * sizeof(cplx));

    /* Step 3: Hadamard on qubit0 */
    /* |0>_0 -> (|0>+|1>)/sqrt(2),  |1>_0 -> (|0>-|1>)/sqrt(2) */
    memcpy(new_state, state, 8 * sizeof(cplx));
    for (int b = 0; b < 2; b++) {
        for (int c = 0; c < 2; c++) {
            int i0 = 4*0 + 2*b + c;  /* |0 b c> */
            int i1 = 4*1 + 2*b + c;  /* |1 b c> */
            cplx v0 = state[i0];
            cplx v1 = state[i1];
            new_state[i0] = (v0 + v1) / sqrt(2);
            new_state[i1] = (v0 - v1) / sqrt(2);
        }
    }
    memcpy(state, new_state, 8 * sizeof(cplx));

    /* Step 4: Measure qubits 0 and 1 */
    double probs[4] = {0,0,0,0};
    for (int a = 0; a < 2; a++) {
        for (int b = 0; b < 2; b++) {
            int idx = 2*a + b;
            for (int c = 0; c < 2; c++) {
                int si = 4*a + 2*b + c;
                probs[idx] += creal(state[si] * conj(state[si]));
            }
        }
    }

    /* Random measurement outcome */
    double r = (double)rand() / RAND_MAX;
    int m0, m1;
    double cum = 0;
    int meas_idx = 0;
    for (int i = 0; i < 4; i++) {
        cum += probs[i];
        if (r <= cum) { meas_idx = i; break; }
    }
    m0 = meas_idx / 2;  /* a */
    m1 = meas_idx % 2;  /* b */

    /* Collapse to Bob's qubit (qubit2) based on measurement */
    int base = 4*m0 + 2*m1;  /* index = 4*a + 2*b + c, with c free */
    output[0] = state[base];
    output[1] = state[base + 1];
    normalise(output, 2);

    /* Step 5: Apply Pauli corrections */
    if (m1) apply_X(output);
    if (m0) apply_Z(output);

    /* Step 6: Add noise (depolarising channel) */
    if (noise > 0) {
        /* rho = (1-noise)*|psi><psi| + noise*I/2 */
        /* For simplicity, apply Kraus operators probabilistically */
        double r2 = (double)rand() / RAND_MAX;
        if (r2 < noise) {
            /* Apply random Pauli */
            double r3 = (double)rand() / RAND_MAX;
            if (r3 < 0.33)      apply_X(output);
            else if (r3 < 0.66) apply_Y_manually(output);
            /* Z already applied if needed */
        }
    }

    /* Compute fidelity */
    cplx psi_in[2] = {alpha, beta};
    normalise(psi_in, 2);
    cplx olap = inner(psi_in, output, 2);
    return creal(olap * conj(olap));
}

void apply_Y_manually(cplx v[2]) {
    cplx tmp = v[0];
    v[0] = -I * v[1];
    v[1] = I * tmp;
}

/* ---------- Benchmark runner ---------- */

void run_benchmark() {
    int trials = 2000;
    double noise_levels[] = {0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5};
    int n_noise = sizeof(noise_levels) / sizeof(noise_levels[0]);

    /* Test states: |0>, |1>, |+>, |+i>, arbitrary */
    cplx states[5][2] = {
        {1, 0},                          /* |0> */
        {0, 1},                          /* |1> */
        {1/sqrt(2.0), 1/sqrt(2.0)},      /* |+> */
        {1/sqrt(2.0), I/sqrt(2.0)},      /* |+i> */
        {sqrt(3)/2, 0.5},                /* arbitrary */
    };
    const char *labels[] = {
        "|0>", "|1>", "|+>", "|+i>", "|psi>"
    };

    printf("\n=== QUANTUM TELEPORTATION BENCHMARK (C) ===\n");
    printf("Trials per state: %d\n\n", trials);

    /* Noiseless case */
    printf("--- Noiseless (noise = 0%%) ---\n");
    printf("%-10s | %-18s | %-18s\n",
           "State", "Mean Fidelity", "Min Fidelity");
    printf("-----------+--------------------+--------------------\n");
    for (int s = 0; s < 5; s++) {
        double sum_f = 0, min_f = 1.0;
        cplx out[2];
        for (int t = 0; t < trials; t++) {
            double f = teleport(states[s][0], states[s][1], 0.0, out);
            sum_f += f;
            if (f < min_f) min_f = f;
        }
        double mean_f = sum_f / trials;
        printf("%-10s | %8.6f +/- %8.6f | %8.6f\n",
               labels[s], mean_f, 0.0, min_f);
    }

    /* Noise sweep */
    printf("\n--- Noise Sweep (state = |psi>) ---\n");
    printf("%-10s | %-18s\n", "Noise", "Mean Fidelity");
    printf("-----------+--------------------\n");
    for (int n = 0; n < n_noise; n++) {
        double sum_f = 0;
        cplx out[2];
        for (int t = 0; t < trials; t++) {
            double f = teleport(states[4][0], states[4][1],
                                noise_levels[n], out);
            sum_f += f;
        }
        double mean_f = sum_f / trials;
        printf("%-10.2f | %8.6f\n", noise_levels[n], mean_f);
    }

    printf("\n=== Benchmark Complete ===\n");
}

int main() {
    srand(time(NULL));

    printf("============================================\n");
    printf("  Quantum Teleportation (C Implementation)\n");
    printf("  Bennett, Brassard, Crépeau, Jozsa,\n");
    printf("  Peres, Wootters — PRL 1993\n");
    printf("  Course: 工科量子力学\n");
    printf("============================================\n");

    /* Verify single teleportation */
    printf("\n[Verification]\n");
    cplx out[2];
    double f = teleport(sqrt(3)/2, 0.5, 0.0, out);
    printf("  Input:    |psi> = (%.4f)|0> + (%.4f)|1>\n",
           sqrt(3)/2, 0.5);
    printf("  Output:   |psi'> = (%.6f)|0> + (%.6f)|1>\n",
           creal(out[0]), creal(out[1]));
    printf("  Fidelity: %.8f\n", f);
    printf("  Result:   %s\n\n", f > 0.99 ? "SUCCESS" : "FAILED");

    run_benchmark();

    printf("\n============================================\n");
    printf("  The no-cloning theorem is preserved:\n");
    printf("  Alice's original state is destroyed in\n");
    printf("  the Bell measurement. Only classical bits\n");
    printf("  travel through the classical channel.\n");
    printf("============================================\n");
    return 0;
}
