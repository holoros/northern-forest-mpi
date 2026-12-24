"""Graphical abstract for the northern-forest-mpi Zenodo record. Reads data/ from the repository archive.
Usage: python make_graphical_abstract.py <repo_dir> <out.png> [--doi 10.5281/zenodo.N]"""
import sys, matplotlib
matplotlib.use("Agg")
import matplotlib.ticker
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd, numpy as np
R, OUT = sys.argv[1], sys.argv[2]
DOI = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else None
INK = "#1F2A24"; plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "axes.edgecolor": "#8A928C"})
st = ["ME", "NH", "VT", "MI", "WI", "MN"]
M = [("fvs", "FVS default", "#B23A2E"), ("cbm_gated", "CBM-CFS3, FVS curves", "#D4782F"), ("cem", "CEM", "#3A8FB7"),
     ("E_state", "Ensemble", "#2E7D4F")]
s1 = pd.read_csv(f"{R}/data/fig1_scorecard_v5b.csv"); s1 = s1[s1.in_headline_scorecard == True]
s2 = pd.read_csv(f"{R}/data/fig2_components.csv")
s2 = s2[(s2.in_headline_scorecard) & (s2.component == "C2_uncut") & (s2.quantity == "mortality")]
fig, ax = plt.subplots(1, 2, figsize=(9.0, 4.2), dpi=300)
x = np.arange(len(st)); off = np.linspace(-0.27, 0.27, len(M))
for k, (m, lab, c) in enumerate(M):
    for panel, d, col, lo, hi in ((0, s1, "MPI", "lo95", "hi95"), (1, s2, "ratio_model_over_obs", "lo95_scorer_draws", "hi95_scorer_draws")):
        for i, s in enumerate(st):
            r = d[(d.state == s) & (d.model == m)]
            if r.empty or not np.isfinite(r[col].iloc[0]): continue
            r = r.iloc[0]; tier2 = panel == 0 and int(r.tier) == 2
            ax[panel].plot([x[i] + off[k]] * 2, [r[lo], r[hi]], color=c, lw=1.4)
            ax[panel].plot(x[i] + off[k], r[col], "o", ms=6, mec=c, mfc="white" if tier2 else c, mew=1.4)
ax[0].set_ylim(0, 100); ax[0].set_ylabel("Model Performance Index (0 to 100)")
ax[0].set_title("(a) Overall score, 95% interval", loc="left", fontweight="bold", fontsize=11.5)
ax[1].axhline(1, color=INK, lw=0.9); ax[1].set_yscale("log"); ax[1].set_ylim(0.1, 3)
ax[1].yaxis.set_minor_locator(matplotlib.ticker.NullLocator()); ax[1].set_yticks([0.1, 0.25, 0.5, 1, 2]); ax[1].set_yticklabels(["0.1", "0.25", "0.5", "1", "2"])
ax[1].set_ylabel("Predicted / observed (log scale)")
ax[1].set_title("(b) Mortality on uncut plots", loc="left", fontweight="bold", fontsize=11.5)
for a in ax:
    a.set_xticks(x); a.set_xticklabels(st); a.spines[["top", "right"]].set_visible(False)
fig.legend([Line2D([], [], marker="o", color=c, ms=6) for _, _, c in M], [l for _, l, _ in M],
           loc="lower center", ncol=4, frameon=False, fontsize=10.5)
fig.suptitle("Carbon projection models scored against US Forest Service FIA remeasurements in six states",
             fontsize=11, fontweight="bold", x=0.01, ha="left")
fig.text(0.98, 0.005, ("doi:" + DOI if DOI else "github.com/holoros/northern-forest-mpi") + "  ·  hollow = partially scored",
         ha="right", fontsize=8, color="#5E6862")
fig.tight_layout(rect=(0, 0.08, 1, 0.94)); fig.savefig(OUT, facecolor="white"); print("ok", OUT)
