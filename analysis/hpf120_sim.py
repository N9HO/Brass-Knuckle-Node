#!/usr/bin/env python3
"""
HPF-120 response simulation -- REJECTED DESIGN, kept as evidence.

See docs/filter-decision.md. This filter was designed, simulated, and then
not used, because the N6ARA TinyFilter does the same job off the shelf and
also rejects broadcast FM, which this design does not.

5-element Chebyshev high-pass (0.1 dB ripple), 50 ohm, design corner 120 MHz.
Topology, antenna end to SDR end:

    IN --[GDT]-- C1 --+-- C3 --+-- C5 --[clamp]-- OUT
                      |        |
                      L2       L4
                      |        |
                     GND      GND

Models the as-built version: nearest standard component values, finite
inductor Q, capacitor ESR, and the parasitic shunt capacitance of the gas
discharge tube (input) and the diode clamp (output).

Run:  python3 hpf_sim.py
Out:  hpf120_response.csv, hpf120_response.png
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

Z0 = 50.0

# ---------------------------------------------------------------- design ---
FC = 120e6  # design corner, Hz
# Chebyshev 0.1 dB ripple, n=5 prototype g-values
G = [1.1468, 1.3712, 1.9750, 1.3712, 1.1468]

wc = 2 * np.pi * FC
c_ideal = [1.0 / (wc * Z0 * G[i]) for i in (0, 2, 4)]  # series caps
l_ideal = [Z0 / (wc * G[i]) for i in (1, 3)]  # shunt inductors

# ------------------------------------------------------------- as-built ---
# Standard E24 values chosen by grid search over the E24 series to maximize
# return loss across 144-148 MHz while keeping HF rejection. These beat the
# textbook nearest-value pick (22/13/47) on match, loss, AND HF rejection.
C1 = C5 = 27e-12
C3 = 13e-12
L2 = L4 = 43e-9

Q_L = 60.0  # air-wound inductor Q at 144 MHz, conservative
ESR_C = 0.10  # C0G ceramic ESR, ohms
C_GDT = 1.0e-12  # gas discharge tube self-capacitance
C_CLAMP = 1.5e-12  # back-to-back diode clamp capacitance


def series(Z):
    return np.array([[np.ones_like(Z), Z], [np.zeros_like(Z), np.ones_like(Z)]])


def shunt(Y):
    return np.array([[np.ones_like(Y), np.zeros_like(Y)], [Y, np.ones_like(Y)]])


def cascade(mats):
    out = mats[0]
    for m in mats[1:]:
        out = np.einsum("ijf,jkf->ikf", out, m)
    return out


def response(freqs, ideal=False):
    w = 2 * np.pi * freqs
    j = 1j

    if ideal:
        zc = [1.0 / (j * w * c) for c in (c_ideal[0], c_ideal[1], c_ideal[2])]
        yl = [1.0 / (j * w * l) for l in (l_ideal[0], l_ideal[1])]
        net = [series(zc[0]), shunt(yl[0]), series(zc[1]),
               shunt(yl[1]), series(zc[2])]
    else:
        zc1 = ESR_C + 1.0 / (j * w * C1)
        zc3 = ESR_C + 1.0 / (j * w * C3)
        zc5 = ESR_C + 1.0 / (j * w * C5)
        # inductor with series loss resistance from Q at 144 MHz
        rl = (2 * np.pi * 144e6) * L2 / Q_L
        zl2 = rl + j * w * L2
        zl4 = rl + j * w * L4
        net = [
            shunt(j * w * C_GDT),
            series(zc1),
            shunt(1.0 / zl2),
            series(zc3),
            shunt(1.0 / zl4),
            series(zc5),
            shunt(j * w * C_CLAMP),
        ]

    A, B = cascade(net)[0]
    C, D = cascade(net)[1]
    s21 = 2.0 / (A + B / Z0 + C * Z0 + D)
    s11 = (A + B / Z0 - C * Z0 - D) / (A + B / Z0 + C * Z0 + D)
    return 20 * np.log10(np.abs(s21)), 20 * np.log10(np.abs(s11))


def main():
    print("Ideal design values at fc = %.0f MHz:" % (FC / 1e6))
    print("  C1, C5 = %.1f pF   C3 = %.1f pF" % (c_ideal[0] * 1e12, c_ideal[1] * 1e12))
    print("  L2, L4 = %.1f nH" % (l_ideal[0] * 1e9))
    print("As-built: C1,C5=27pF  C3=13pF  L2,L4=43nH\n")

    f = np.logspace(np.log10(1e6), np.log10(500e6), 4000)
    s21, s11 = response(f)

    # Table of the frequencies that matter operationally
    marks = [1.8e6, 3.5e6, 7e6, 14e6, 21e6, 28e6, 50e6, 88e6,
             100e6, 108e6, 120e6, 144e6, 146e6, 148e6, 155e6, 220e6, 440e6]
    print("  Freq (MHz)     S21 (dB)     S11 (dB)")
    rows = []
    for fm in marks:
        a, b = response(np.array([fm]))
        print("  %9.1f   %10.2f   %10.2f" % (fm / 1e6, a[0], b[0]))
        rows.append((fm / 1e6, a[0], b[0]))

    np.savetxt(
        "hpf120_response.csv",
        np.column_stack([f / 1e6, s21, s11]),
        delimiter=",",
        header="freq_mhz,s21_db,s11_db",
        comments="",
        fmt="%.6f",
    )

    # 144 MHz insertion loss and return loss
    a, b = response(np.array([144e6]))
    print("\n  Passband at 144 MHz:  IL %.2f dB, RL %.1f dB" % (-a[0], -b[0]))

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.semilogx(f / 1e6, s21, lw=2, color="#8b1a1a", label="S21 (insertion)")
    ax.semilogx(f / 1e6, s11, lw=1.2, color="#4a6fa5", ls="--", label="S11 (return)")
    ax.axvspan(144, 148, color="#2e7d32", alpha=0.18, label="2 m band")
    ax.axvspan(1.8, 30, color="#c62828", alpha=0.12, label="HF (the threat)")
    ax.set_xlim(1, 500)
    ax.set_ylim(-120, 5)
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("dB")
    ax.set_title("HPF-120 as-built response (ideal components, no board parasitics)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(loc="lower right", fontsize=9)
    fig.text(0.5, 0.005,
             "Real builds floor out at roughly -55 to -70 dB from shield "
             "leakage and lead length, not from these values.",
             ha="center", fontsize=8, style="italic", color="#555")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig("hpf120_response.png", dpi=150)
    print("\nWrote hpf120_response.csv and hpf120_response.png")


if __name__ == "__main__":
    main()
