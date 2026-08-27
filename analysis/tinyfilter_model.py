#!/usr/bin/env python3
"""
Reconstruction of the N6ARA/K6STR TinyFilter topology, to estimate what it
does at HF -- the number that matters for skimmer-node survivability and that
the published specs do not give.

Per K6STR's design document: third-order Chebyshev bandpass, 0.25 dB ripple,
three shunt parallel-LC resonators using 30 nH inductors (39.6 pF to resonate
at 146 MHz), two inter-resonator coupling capacitors, two end capacitors.

    IN --C01--+--C12--+--C23--+--C34-- OUT
              |       |       |
            L||C1   L||C2   L||C3
              |       |       |
             GND     GND     GND

This is MY reconstruction from the published topology, not their actual
component values (their real values include parasitic compensation and
trimmers). Treat the output as an order-of-magnitude estimate to compare a
real sweep against, not as a specification.

Inductor Q is back-solved so the modelled insertion loss matches their
published ~3 dB at 146 MHz, which calibrates the loss model.
"""

import numpy as np
from scipy.optimize import brentq

Z0 = 50.0
F0 = 146e6
W0 = 2 * np.pi * F0
L = 30e-9
C_RES = 1.0 / (W0**2 * L)
FBW = 4.0 / 146.0  # 144-148 MHz
RIPPLE_DB = 0.25
N = 3


def chebyshev_g(n, ripple_db):
    beta = np.log(1.0 / np.tanh(ripple_db / 17.37))
    gamma = np.sinh(beta / (2.0 * n))
    a = [np.sin((2 * k - 1) * np.pi / (2 * n)) for k in range(1, n + 1)]
    b = [gamma**2 + np.sin(k * np.pi / n) ** 2 for k in range(1, n + 1)]
    g = [2.0 * a[0] / gamma]
    for k in range(2, n + 1):
        g.append(4.0 * a[k - 2] * a[k - 1] / (b[k - 2] * g[k - 2]))
    return [1.0] + g + [1.0]  # g0 ... g(n+1); n odd -> g(n+1)=1


def design():
    g = chebyshev_g(N, RIPPLE_DB)
    b = W0 * C_RES  # susceptance slope of each resonator

    GA = 1.0 / Z0  # source/load conductance
    J = [np.sqrt(FBW * GA * b / (g[0] * g[1]))]
    for k in range(1, N):
        J.append(FBW * b / np.sqrt(g[k] * g[k + 1]))
    J.append(np.sqrt(FBW * GA * b / (g[N] * g[N + 1])))

    # series-capacitor J-inverters
    Cc = [j / W0 for j in J]
    # resonator shunt C reduced by the adjacent inverter capacitances
    Cs = []
    for k in range(N):
        Cs.append(C_RES - Cc[k] - Cc[k + 1])
    return Cc, Cs


def s21(freqs, Q):
    Cc, Cs = design()
    w = 2 * np.pi * freqs
    j = 1j
    Rl = W0 * L / Q  # inductor series loss

    def ser(Z):
        return np.array([[np.ones_like(Z), Z], [np.zeros_like(Z), np.ones_like(Z)]])

    def sh(Y):
        return np.array([[np.ones_like(Y), np.zeros_like(Y)], [Y, np.ones_like(Y)]])

    mats = []
    for k in range(N):
        mats.append(ser(1.0 / (j * w * Cc[k])))
        y = 1.0 / (Rl + j * w * L) + j * w * Cs[k]
        mats.append(sh(y))
    mats.append(ser(1.0 / (j * w * Cc[N])))

    M = mats[0]
    for m in mats[1:]:
        M = np.einsum("ijf,jkf->ikf", M, m)
    A, B = M[0]
    C, D = M[1]
    return 20 * np.log10(np.abs(2.0 / (A + B / Z0 + C * Z0 + D)))


def main():
    Cc, Cs = design()
    print("Reconstructed topology (146 MHz, 30 nH resonators):")
    print("  resonator C (total)  %.2f pF" % (C_RES * 1e12))
    print("  end caps  C01/C34    %.2f pF" % (Cc[0] * 1e12))
    print("  coupling  C12/C23    %.2f pF" % (Cc[1] * 1e12))
    print("  shunt C at resonators %s pF"
          % ", ".join("%.2f" % (c * 1e12) for c in Cs))

    # Back-solve inductor Q to match the published ~3 dB insertion loss
    f0 = np.array([F0])
    Q = brentq(lambda q: s21(f0, q)[0] + 3.0, 5, 400)
    print("\n  Inductor Q that reproduces the published 3 dB IL: %.0f" % Q)

    print("\n  Freq (MHz)    est. S21 (dB)")
    for fm in [1.8e6, 3.5e6, 7e6, 14e6, 21e6, 28e6, 50e6, 100e6,
               144e6, 146e6, 148e6, 220e6, 288e6, 440e6]:
        print("  %9.1f   %12.1f" % (fm / 1e6, s21(np.array([fm]), Q)[0]))

    print("\n  Modelled 288 MHz (first harmonic): %.0f dB -- published spec ~70 dB"
          % s21(np.array([288e6]), Q)[0])

    f = np.logspace(np.log10(1e6), np.log10(1e9), 4000)
    r = s21(f, Q)
    np.savetxt("tinyfilter_response.csv", np.column_stack([f / 1e6, r]),
               delimiter=",", header="freq_mhz,s21_db", comments="", fmt="%.6f")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.semilogx(f / 1e6, np.maximum(r, -140), lw=2, color="#1f5c8b")
    ax.axvspan(144, 148, color="#2e7d32", alpha=0.18, label="2 m band")
    ax.axvspan(1.8, 30, color="#c62828", alpha=0.12, label="HF (the threat)")
    ax.axvspan(88, 108, color="#ef6c00", alpha=0.14, label="broadcast FM")
    ax.axhline(-70, color="#777", ls=":", lw=1.2)
    ax.text(1.3, -67, "~70 dB: measured package floor at 288 MHz",
            fontsize=8, color="#555")
    ax.set_xlim(1, 1000)
    ax.set_ylim(-140, 5)
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("S21 (dB)")
    ax.set_title("TinyFilter -- reconstructed topology, modelled response")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="lower right", fontsize=9)
    fig.text(0.5, 0.005,
             "Reconstruction from the published topology, not N6ARA's actual "
             "values. Deep stopband numbers are headroom, not a prediction -- "
             "package leakage sets the real floor.",
             ha="center", fontsize=8, style="italic", color="#555")
    fig.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig("tinyfilter_response.png", dpi=150)
    print("\n  Wrote tinyfilter_response.csv and tinyfilter_response.png")


if __name__ == "__main__":
    main()
