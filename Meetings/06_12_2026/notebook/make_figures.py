"""Figures and numbers of the meeting of 06/12/2026: FORBAC on the same footing as MLCC.

Before (06e): FORBAC priced at 400 EUR/m of lane and ceiling P_inf = 50 %.
Now: FORBAC priced at the average unit cost of the MLCC plan (cost A, ~232 EUR/m) and ceiling P_inf = the highest
all-trip share of the MLCC lookup table (complete network, ~25 %); k re-calibrated on Grenoble 2017-2022.

Reads (never recomputes a model):
  results/uniform_cost_scenarios/budget_to_share.csv, key_numbers.csv, constants.csv   (06e, the "before")
  results/uniform_cost_scenarios/budget_to_share_forbac_matched.csv                    (paper notebook, the "now")
Writes ../figures/fig{1,2}_*.{pdf,png} and ../slides/values.tex.
    python Meetings/06_12_2026/notebook/make_figures.py
"""
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
OUT, SL = HERE / "figures", HERE / "slides"
U = ROOT / "results" / "uniform_cost_scenarios"
old = pd.read_csv(U / "budget_to_share.csv")
new = pd.read_csv(U / "budget_to_share_forbac_matched.csv")
res = pd.read_csv(U / "key_numbers.csv", encoding="utf-8-sig", index_col=0).loc["A"]
cst = pd.read_csv(U / "constants.csv", index_col=0)["value"]
TAGS = ["0.17", "0.21", "0.25"]
B = new.budget_meur.to_numpy()
mlcc = new.mlcc.to_numpy()
B_DONE, C_F, P_INF = res.B_done_meur, res.eur_per_m_avg, mlcc.max()
assert np.allclose(old.ours_A.to_numpy(), mlcc, atol=1e-4)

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


def budget_for(s, gain=2.5):
    s = np.asarray(s); i = np.where(s >= s[0] + gain - 1e-9)[0]
    return float(B[i[0]]) if len(i) else np.nan


def crossing(f):
    d = np.asarray(f) - mlcc
    if d[-1] < 0:
        return np.nan
    below = np.where(d < 0)[0]
    return float(B[below[-1] + 1]) if len(below) else 0.0


# k of the new FORBAC (same formula as the paper notebook), to quote it
P17, dP, dU = cst.P2017_pct / 100, cst.dP_obs_pp / 100, cst.dU_obs_km
alpha = {"0.17": (1 - math.exp(-cst["k_0.17"] * dU)) * (0.5 - P17) / dP, "0.21": 0.21, "0.25": 0.25}
k_new = {t: -math.log(1 - a * dP / (P_INF / 100 - P17)) / dU for t, a in alpha.items()}

# ---- Figure 1: before / now, side by side --------------------------------------------------------------------
m = B <= 150
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, df, title in ((axs[0], old, "before: 400 €/m, $P_\\infty$ = 50 %"),
                      (axs[1], new, f"now: {C_F:.0f} €/m, $P_\\infty$ = {P_INF:.0f} % (same as MLCC)")):
    ax.plot(B[m], mlcc[m], color=OURS, lw=3, label="MLCC")
    for t in TAGS:
        ax.plot(B[m], df[f"forbac_{t}"].to_numpy()[m], color=FO[t], lw=2, label=f"FORBAC, α = {t}")
    ax.axvline(B_DONE, color=MUTED, lw=1, ls=":")
    ax.text(B_DONE + 1.5, 13.3, "MLCC network\ncomplete", color=INK2, fontsize=10, va="bottom")
    ax.set(title=title, xlabel="money spent from 2026 (M€)", xlim=(0, 150), ylim=(13, 30))
    ax.title.set_fontsize(13)
axs[1].axhline(P_INF, color=INK2, lw=0.8, ls="--", zorder=0)
axs[0].set_ylabel("share of all trips\nmade by bike (%)")
axs[0].legend(loc="upper left", fontsize=10, frameon=False)
save(fig, "fig1_forbac_before_now")

# ---- Figure 2: budget for +2.5 points, before / now ----------------------------------------------------------
b_mlcc = budget_for(mlcc)
b_old = [res[f"forbac_{t}_budget_2p5"] for t in TAGS]
b_new = [budget_for(new[f"forbac_{t}"]) for t in TAGS]
fig, ax = plt.subplots(figsize=(8.5, 3.6))
labels = ["MLCC"] + [f"FORBAC, α = {t}" for t in TAGS]
y = np.arange(4)[::-1]
ax.scatter([b_mlcc], [y[0]], s=90, color=OURS, zorder=3)
ax.text(b_mlcc + 0.4, y[0], f"{b_mlcc:.1f}", va="center", fontsize=11)
for yy, t, bo, bn in zip(y[1:], TAGS, b_old, b_new):
    ax.annotate("", (bn, yy), (bo, yy), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2))
    ax.scatter([bo], [yy], s=70, facecolor="white", edgecolor=FO[t], lw=1.8, zorder=3)
    ax.scatter([bn], [yy], s=90, color=FO[t], zorder=3)
    ax.text(bo + 0.4, yy + 0.18, f"{bo:.1f}", va="bottom", fontsize=10, color=MUTED)
    ax.text(bn - 0.4, yy + 0.18, f"{bn:.1f}", va="bottom", ha="right", fontsize=11)
ax.set_yticks(y, labels); ax.tick_params(axis="y", length=0)
ax.set(xlabel="money for +2.5 points of all-trip share (M€)", xlim=(0, 24), ylim=(-0.6, 3.6))
ax.scatter([], [], s=70, facecolor="white", edgecolor=INK2, label="before (400 €/m, 50 %)")
ax.scatter([], [], s=90, color=INK2, label=f"now ({C_F:.0f} €/m, {P_INF:.0f} %)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=10, frameon=False)
save(fig, "fig2_budget_for_2p5_before_now")

# ---- values.tex ----------------------------------------------------------------------------------------------
TN = {"0.17": "Seventeen", "0.21": "TwentyOne", "0.25": "TwentyFive"}
f1 = lambda x: "never" if not np.isfinite(x) else f"{x:.1f}"
fz = lambda x: "never" if not np.isfinite(x) else f"{x:.0f}"
V = {"StartAll": f"{mlcc[0]:.1f}", "ShareComplete": f"{P_INF:.1f}", "PInf": f"{P_INF:.0f}", "CostF": f"{C_F:.0f}",
     "BDone": f"{B_DONE:.1f}", "BudMLCC": f"{b_mlcc:.1f}", "OursTen": f"{np.interp(10, B, mlcc):.1f}",
     "AlphaSeventeen": f"{alpha['0.17']:.3f}"}
for t, tn in TN.items():
    fo_old, fo_new = old[f"forbac_{t}"].to_numpy(), new[f"forbac_{t}"].to_numpy()
    V.update({f"KOld{tn}": f"{1e3 * cst[f'k_{t}']:.2f}", f"KNew{tn}": f"{1e3 * k_new[t]:.2f}",
              f"BudOld{tn}": f1(budget_for(fo_old)), f"BudNew{tn}": f1(budget_for(fo_new)),
              f"RatioOld{tn}": f1(budget_for(fo_old) / b_mlcc), f"RatioNew{tn}": f1(budget_for(fo_new) / b_mlcc),
              f"TenOld{tn}": f1(np.interp(10, B, fo_old)), f"TenNew{tn}": f1(np.interp(10, B, fo_new)),
              f"DoneOld{tn}": f1(np.interp(B_DONE, B, fo_old)), f"DoneNew{tn}": f1(np.interp(B_DONE, B, fo_new)),
              f"EndOld{tn}": f1(np.interp(150, B, fo_old)), f"EndNew{tn}": f1(np.interp(150, B, fo_new)),
              f"CrossOld{tn}": fz(crossing(fo_old)), f"CrossNew{tn}": fz(crossing(fo_new))})
assert all(k.isalpha() for k in V)
SL.joinpath("values.tex").write_text("% Written by ../notebook/make_figures.py -- do not edit by hand\n"
                                     + "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in V.items()) + "\n",
                                     encoding="utf-8")
print(pd.Series(V).to_string())
