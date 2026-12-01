"""Draws the main result (GraphCast minus HRES, benchmark scoring vs station scoring) from fair_hres_comparison.csv.

Usage: python make_reversal_figure.py fair_hres_comparison.csv fig4_benchmark_vs_stations.png
"""
import sys
import pandas as pd
import matplotlib.pyplot as plt

src, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(src)
regions = ["Kazakhstan", "Germany", "US N. Plains"]
fig, axes = plt.subplots(1, 3, figsize=(14, 3.8), sharey=True)
for ax, r in zip(axes, regions):
    g = d[d.region == r].sort_values("lead")
    days = g.lead / 24
    for col, label, color in [("d_fair", "standard benchmark (each model vs its own analysis)", "#7f7f7f"),
                              ("d_station", "real weather stations", "#1f77b4")]:
        ax.errorbar(days, g[col], yerr=[g[col] - g[col + "_lo"], g[col + "_hi"] - g[col]],
                    marker="o", capsize=3, color=color, label=label)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_title(r)
    ax.set_xlabel("Lead time (days)")
    ax.grid(alpha=0.3)
axes[0].set_ylabel("RMSE GraphCast - HRES (K)\nbelow 0: GraphCast better")
axes[0].legend(fontsize=8, loc="lower right")
fig.suptitle("2 m temperature, 2020: who wins depends on the reference in Kazakhstan", fontsize=12)
fig.tight_layout()
fig.savefig(out, dpi=200)
print("saved", out)
