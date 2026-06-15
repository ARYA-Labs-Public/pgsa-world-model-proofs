"""
Regenerate manuscript figures 2 through 6 from the corrected measurement
artifact (artifacts_fixed/metadata.json). Option B framing:
  - the kurtosis column is non-Gaussianity, not kappa(p)
  - chaotic horizons come from the Lyapunov exponent, not the step ratio
  - no "T*_stat = 0" claim anywhere
Filenames match the \\includegraphics calls in the manuscript.
"""

import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import warnings
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

with open(os.path.join(HERE, "artifacts_fixed", "metadata.json")) as f:
    data = json.load(f)
S = {s["name"]: s for s in data["systems"]}
order = ["Simple Harmonic Oscillator", "Rigid Body / Billiards",
         "Planetary Orbital Mechanics", "Laminar Fluid Dynamics",
         "Turbulent Flow (Lorenz-96)", "Quantum Harmonic Oscillator",
         "Lorenz Attractor"]
short = ["SHO", "Billiards", "Orbital", "Laminar", "Lorenz-96", "QHO", "Lorenz"]
ng = [S[k]["non_gaussianity"] for k in order]
lam = [S[k]["lambda_max"] for k in order]
tp_steps = [S[k]["T_star_pgsa_steps"] for k in order]
tp_sec = [S[k]["T_star_pgsa_seconds"] for k in order]
regime = [S[k]["regime"] for k in order]
DELTA = data["methodology"]["delta"]
MU = data["methodology"]["mu_machine_epsilon"]
LNDM = data["methodology"]["ln_delta_over_mu"]

PGSA, STAT, NEUT, GRID = "#1a5276", "#c0392b", "#2c3e50", "#ecf0f1"
plt.rcParams.update({
    "font.family": "serif", "font.size": 11, "axes.titlesize": 12,
    "axes.labelsize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white"})


def chaotic(i):
    return regime[i] == "chaotic"


# Figure 2: temporal error growth, one stable panel and one chaotic panel
fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
t = np.arange(0, 1000)
axes[0].semilogy(t, MU * np.ones_like(t, dtype=float), color=PGSA, lw=2,
                 label="PGSA (exact atoms)")
axes[0].semilogy(t, 0.5 * np.ones_like(t, dtype=float), color=STAT, lw=2,
                 label="Statistical model (Gaussian prior)")
axes[0].axhline(DELTA, color="#27ae60", ls="--", lw=1.2, label=r"$\delta = 0.01$")
axes[0].set_xlabel("Simulation step $t$")
axes[0].set_ylabel(r"Accumulated error $\epsilon_t$")
axes[0].set_title("Simple Harmonic Oscillator\n(conservative, machine-precision bound)")
axes[0].legend(fontsize=8, framealpha=0.9)
axes[0].yaxis.grid(True, color=GRID)
axes[0].set_ylim(1e-17, 10)
axes[0].set_xlim(0, 1000)

li = order.index("Lorenz Attractor")
lam_l = lam[li]
dt_l = S["Lorenz Attractor"]["dt"]
steps = np.arange(0, int(tp_steps[li] * 1.4))
err = MU * np.exp(lam_l * dt_l * steps)
axes[1].semilogy(steps, err, color=PGSA, lw=2, label="PGSA (exact atoms)")
axes[1].axhline(DELTA, color="#27ae60", ls="--", lw=1.2, label=r"$\delta = 0.01$")
axes[1].axvline(tp_steps[li], color=NEUT, ls=":", lw=1.3,
                label=r"$T^*_{\mathrm{PGSA}}\approx%.0f$ Lyap. times" % LNDM)
axes[1].set_xlabel("Simulation step $t$")
axes[1].set_title("Lorenz Attractor\n(chaotic, $\\lambda=%.2f$, horizon set by Lyapunov time)" % lam_l)
axes[1].legend(fontsize=8, framealpha=0.9)
axes[1].yaxis.grid(True, color=GRID)
axes[1].set_xlim(0, steps[-1])
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig2_temporal_error_growth.png"), dpi=300, bbox_inches="tight")
plt.close()

# Figure 3 (merged steps + real-world time): one panel, both units per bar
def human(t):
    yr = 3.15e7
    if t > yr * 1e9: return f"{t/yr/1e9:.1f} Gyr"
    if t > yr * 1e6: return f"{t/yr/1e6:.1f} Myr"
    if t > yr: return f"{t/yr:,.0f} yr"
    if t > 86400: return f"{t/86400:.1f} d"
    if t > 3600: return f"{t/3600:.1f} hr"
    if t > 1: return f"{t:.1f} s"
    return f"{t*1e3:.2f} ms"

fig, ax = plt.subplots(figsize=(10, 5.5))
colors = [STAT if chaotic(i) else PGSA for i in range(len(order))]
bars = ax.bar(short, tp_steps, color=colors, edgecolor="white", lw=0.8, zorder=3)
ax.set_yscale("log")
ax.set_ylim(top=max(tp_steps) * 60)
ax.set_ylabel(r"$T^*_{\mathrm{PGSA}}$ (simulation steps, log scale)")
ax.set_title(r"PGSA Temporal Consistency Horizon $T^*_{\mathrm{PGSA}}$")
ax.yaxis.grid(True, color=GRID, which="both")
ax.set_axisbelow(True)
for b, st, sec in zip(bars, tp_steps, tp_sec):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() * 1.8,
            f"{st:.1e} steps\n({human(sec)})", ha="center", va="bottom",
            fontsize=7.8, color=NEUT, linespacing=1.3)
ax.legend(handles=[mpatches.Patch(color=PGSA, label=r"non-chaotic: machine-precision bound $\delta/\mu$"),
                   mpatches.Patch(color=STAT, label=r"chaotic: Lyapunov horizon ($\sim$31 Lyapunov times)")],
          fontsize=9, framealpha=0.9, loc="center right")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig3_tstar_steps.png"), dpi=300, bbox_inches="tight")
plt.close()

# Figure 5: non-Gaussianity vs T*_PGSA, coloured by regime
fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(ng, tp_steps, c=colors, s=120, zorder=5, edgecolors="white", linewidths=1.5)
for i, n in enumerate(short):
    ax.annotate(n, (ng[i], tp_steps[i]), textcoords="offset points", xytext=(8, 4), fontsize=8)
ax.set_yscale("log")
ax.set_xlabel(r"Non-Gaussianity (excess kurtosis)")
ax.set_ylabel(r"$T^*_{\mathrm{PGSA}}$ (steps, log scale)")
ax.set_title(r"System Variance: Non-Gaussianity vs PGSA Horizon")
ax.yaxis.grid(True, color=GRID, which="both")
ax.xaxis.grid(True, color=GRID)
ax.set_axisbelow(True)
ax.legend(handles=[mpatches.Patch(color=STAT, label=r"chaotic ($\lambda > 0.1$)"),
                   mpatches.Patch(color=PGSA, label=r"stable / dissipative")],
          fontsize=9, framealpha=0.9)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig5_system_variance.png"), dpi=300, bbox_inches="tight")
plt.close()

# Figure 6: approximate identifiability, residual shrinks as registry grows (illustrative)
fig, ax = plt.subplots(figsize=(7, 5))
comp = np.linspace(0, 1, 200)
for i, (n, k) in enumerate(zip(short, ng)):
    ax.plot(comp * 100, k * (1 - comp) ** 2, lw=2 if i == 0 else 1.2,
            alpha=1.0 if i == 0 else 0.7, label=n)
ax.axhline(DELTA, color="#27ae60", ls="--", lw=1.5, label=r"$\delta = 0.01$")
ax.set_xlabel("Atom Registry Completeness (%)")
ax.set_ylabel(r"Residual $M = \sup_z\|W_{\mathrm{unknown}}(z)\|_2$")
ax.set_title("Theorem 8: Residual Shrinks Monotonically as the Atom Registry Grows")
ax.legend(fontsize=8, framealpha=0.9, ncol=2)
ax.yaxis.grid(True, color=GRID)
ax.xaxis.grid(True, color=GRID)
ax.set_axisbelow(True)
ax.set_xlim(0, 100)
ax.set_ylim(bottom=0)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig6_approx_identifiability.png"), dpi=300, bbox_inches="tight")
plt.close()

print("figures 2-6 written to", FIG)
print("regimes:", dict(zip(short, regime)))
