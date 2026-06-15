import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import LogLocator
import matplotlib.patches as mpatches

B=json.load(open("solver_validation/BATCH_SUMMARY.json"))["jobs"]
DELTA, MU = 0.01, 2.2e-16
TSTAR_PGSA = DELTA/MU
def kx(k): return max(abs(k-3.0),0.01)
def pixel(k): return max(10, 1e4/kx(k)**2)
def latent(k): return max(100,1e6/kx(k)**2)
def transformer(k,ctx=16): return latent(k)*np.log2(ctx+1)

rows=[("Electromagnetic\n(Cu solenoid)", B["job1_electromagnetic"]["chaos_metrics"]["flux_density_kurtosis_pearson"]),
      ("Modal analysis\n(steel plate)",   B["job2_modal_analysis"]["chaos_metrics"]["frequency_kurtosis_pearson"]),
      ("FEA structural\n(steel beam)",     B["job3_fea_structural"]["chaos_metrics"]["von_mises_kurtosis_pearson"]),
      ("Thermal\n(Al heat sink)",          B["job4_thermal"]["chaos_metrics"]["temperature_kurtosis_pearson"])]
names=[r[0] for r in rows]; ks=[r[1] for r in rows]
P=[TSTAR_PGSA]*4; T=[transformer(k) for k in ks]; L=[latent(k) for k in ks]; X=[pixel(k) for k in ks]

# paper palette (serif, matches figs_data.py)
plt.rcParams.update({"font.family":"serif","font.size":11,"axes.titlesize":12,
                     "figure.facecolor":"white","axes.facecolor":"white"})
PGSA,TRN,LAT,PIX,GRID,NEUT="#1a5276","#5499c7","#e67e22","#c0392b","#ecf0f1","#2c3e50"
x=np.arange(4); w=0.2
fig,ax=plt.subplots(figsize=(10,5.6))
series=[("PGSA (exact, $\\delta/\\mu$)",P,PGSA),("Transformer ($k=16$)",T,TRN),
        ("Latent-space (JEPA)",L,LAT),("Pixel-space",X,PIX)]
for i,(lab,vals,c) in enumerate(series):
    bars=ax.bar(x+(i-1.5)*w, vals, w, color=c, edgecolor="white", lw=0.7, label=lab, zorder=3)
    for b,v in zip(bars,vals):
        if v>=1e12: t="$\\approx$10$^{13}$"
        elif v>=1e6: t=f"{v/1e6:.0f}M"
        elif v>=1e3: t=f"{v/1e3:.0f}k"
        else: t=f"{int(v)}"
        ax.text(b.get_x()+b.get_width()/2, v*1.4, t, ha="center", va="bottom", fontsize=7, color=NEUT)
ax.set_yscale("log"); ax.set_ylim(2e2,2e14)
ax.yaxis.set_major_locator(LogLocator(base=10,numticks=15))
ax.set_ylabel("Temporal-consistency horizon $T^*$ (steps)")
ax.set_title("Cross-paradigm temporal-consistency horizon on engineering systems")
ax.set_xticks(x); ax.set_xticklabels(names, fontsize=9.5)
ax.yaxis.grid(True, which="both", color=GRID, zorder=0)
for i,k in enumerate(ks):
    ax.text(i, 3.0e2, f"$\\kappa={k:.2f}$", ha="center", va="bottom", fontsize=8.5, color=NEUT)
ax.axhline(TSTAR_PGSA, color=PGSA, ls="--", lw=1.1, alpha=0.5, zorder=2)
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5,-0.13), frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig("figures/fig4_four_paradigm_qo.png", dpi=180, bbox_inches="tight")
print("kurtosis:", [round(k,3) for k in ks])
print("pixel :", [f"{v:,.0f}" for v in X])
print("latent:", [f"{v:,.0f}" for v in L])
print("trans :", [f"{v:,.0f}" for v in T])
print("pgsa  :", f"{TSTAR_PGSA:.3e}")
