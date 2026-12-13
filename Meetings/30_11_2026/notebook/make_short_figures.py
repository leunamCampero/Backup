"""Two figures for the short (shareable) deck of 30/11/2026: our model (MLCC, cost by current -> goal LTS,
converted to all trips, no alpha) and FORBAC for its three alpha.

Reads results/uniform_cost_scenarios/budget_to_share.csv (step 06e, columns *_A = cost by current LTS) and writes
Meetings/30_11_2026/figures/short_fig{1,2}_*.{pdf,png}. Run from anywhere:
    python Meetings/30_11_2026/notebook/make_short_figures.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "figures"
d = pd.read_csv(ROOT / "results" / "uniform_cost_scenarios" / "budget_to_share.csv")
B_DONE = 53.1                                   # budget that makes every candidate street LTS 1 (M€)

OURS, INK2, MUTED = "#2A78D6", "#52514E", "#9A9893"
FO = {"0.17": "#F4B08F", "0.21": "#EB6834", "0.25": "#A8401A"}
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": "#E6E4DF"})


def save(fig, name):
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=200)
    plt.close(fig)


# Figure 1: the lookup table -- largest connected LTS 1 network and all-trip share against budget
e = d[d.budget_meur <= 70]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.2))
a1.plot(e.budget_meur, e.lcc1_A, color=OURS, lw=2.5)
a1.set(xlabel="money spent from 2026 (M€)", ylabel="largest connected\nLTS 1 network (km)", ylim=(0, 450))
a2.plot(e.budget_meur, e.ours_A, color=OURS, lw=2.5)
a2.set(xlabel="money spent from 2026 (M€)", ylabel="share of all trips\nmade by bike (%)", ylim=(13, 26))
for ax in (a1, a2):
    ax.set_xlim(0, 70)
    ax.axvline(B_DONE, color=MUTED, lw=1, ls=":")
    ax.text(B_DONE + 1, ax.get_ylim()[0], "network\ncomplete", color=INK2, fontsize=10, va="bottom")
save(fig, "short_fig1_lookup_table")

# Figure 2: ours against FORBAC for the three alpha
e = d[d.budget_meur <= 150]
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.plot(e.budget_meur, e.ours_A, color=OURS, lw=3, label="ours (MLCC, connectivity)")
for a, c in FO.items():
    y = e[f"forbac_{a}"]
    ax.plot(e.budget_meur, y, color=c, lw=2)
    ax.annotate(f"FORBAC α = {a}", (150, y.iloc[-1]), xytext=(4, 0), textcoords="offset points",
                color=c, va="center", fontsize=11, fontweight="bold")
ax.annotate("ours", (25, e.loc[(e.budget_meur - 25).abs().idxmin(), "ours_A"]), xytext=(0, 8),
            textcoords="offset points", color=OURS, fontsize=13, fontweight="bold")
ax.axvline(B_DONE, color=MUTED, lw=1, ls=":")
ax.text(B_DONE + 1, 13.3, "our network\ncomplete", color=INK2, fontsize=10, va="bottom")
ax.set(xlabel="money spent from 2026 (M€)", ylabel="share of all trips\nmade by bike (%)", xlim=(0, 150),
       ylim=(13, 30))
save(fig, "short_fig2_ours_vs_forbac")
print("ok")
