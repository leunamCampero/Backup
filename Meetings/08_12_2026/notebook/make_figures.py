"""Figures and numbers of the meeting of 08/12/2026: FORBAC with k transferred from Paris (correction).

Before (meeting 06/12): k calibrated on Grenoble 2017-2022 with the Paris alpha (0.17 / 0.21 / 0.25). This does not
hold: alpha is the part of the 2018-2023 rise in PARIS due to the network. The FORBAC author transferred k to
Grenoble by comparing the Paris and Grenoble networks and the mode shares at that time.
Now: k = 7.70e-6 / 9.55e-6 / 1.14e-5 per metre of lane (alpha 0.17 / 0.21 / 0.25), values given by the author.
Unchanged: c_F = average unit cost of the MLCC plan (cost A), P_inf = 25 % (highest MLCC all-trip share,
commuting ceiling P_max = 0.5), P0 = 2026 all-trip share. Curves stop when the MLCC network is complete.

Reads (never recomputes a model):
  results/uniform_cost_scenarios/budget_to_share_forbac_matched.csv   (paper notebook, the corrected FORBAC)
  results/uniform_cost_scenarios/key_numbers.csv, constants.csv       (06e: costs and the Grenoble 2017-2022 data)
Writes ../figures/fig{1,2}_*.{pdf,png} and ../slides/values.tex.
    python Meetings/08_12_2026/notebook/make_figures.py
"""
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
OUT, SL = HERE / "figures", HERE / "slides"
OUT.mkdir(exist_ok=True); SL.mkdir(exist_ok=True)
U = ROOT / "results" / "uniform_cost_scenarios"
new = pd.read_csv(U / "budget_to_share_forbac_matched.csv")
res = pd.read_csv(U / "key_numbers.csv", encoding="utf-8-sig", index_col=0).loc["A"]
cst = pd.read_csv(U / "constants.csv", index_col=0)["value"]
TAGS = ["0.17", "0.21", "0.25"]
B = new.budget_meur.to_numpy()
mlcc = new.mlcc.to_numpy()
B_DONE, C_F, P_INF = res.B_done_meur, res.eur_per_m_avg, 25.0
P0 = mlcc[0] / 100
u_km = B * 1e6 / (1000 * C_F)

# k "before": re-calibrated on Grenoble 2017-2022 with the Paris alpha (what meeting 06/12 and the paper used)
P17, dP, dU = cst.P2017_pct / 100, cst.dP_obs_pp / 100, cst.dU_obs_km
alpha = {"0.17": 0.17, "0.21": 0.21, "0.25": 0.25}
k_old = {t: -math.log(1 - a * dP / (P_INF / 100 - P17)) / dU for t, a in alpha.items()}
k_new = {"0.17": 7.70224718334327e-03, "0.21": 9.547888085616106e-03, "0.25": 1.1406607154713417e-02}  # 1/km
old = {t: 100 * (P0 + (P_INF / 100 - P0) * (1 - np.exp(-k_old[t] * u_km))) for t in TAGS}
for t in TAGS:   # the paper notebook must hold the same corrected curves
    chk = 100 * (P0 + (P_INF / 100 - P0) * (1 - np.exp(-k_new[t] * u_km)))
    assert np.allclose(chk, new[f"forbac_{t}"], atol=1e-3), t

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


m = B <= B_DONE + 1e-9
# ---- Figure 1: before / corrected, side by side, up to the complete network -----------------------------------
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, curves, title in ((axs[0], old, "before: $k$ fitted on Grenoble with the Paris $\\alpha$"),
                          (axs[1], {t: new[f"forbac_{t}"].to_numpy() for t in TAGS},
                           "corrected: $k$ transferred from Paris")):
    ax.plot(B[m], mlcc[m], color=OURS, lw=3, label="MLCC")
    for t in TAGS:
        ax.plot(B[m], curves[t][m], color=FO[t], lw=2, label=f"FORBAC, α = {t}")
    ax.axhline(P_INF, color=INK2, lw=0.8, ls="--", zorder=0)
    ax.text(1, P_INF + 0.15, "ceiling 25 %", color=INK2, fontsize=10, va="bottom")
    ax.set(title=title, xlabel="money spent from 2026 (M€)", xlim=(0, B_DONE), ylim=(13, 26))
    ax.title.set_fontsize(13)
axs[0].set_ylabel("share of all trips\nmade by bike (%)")
axs[1].legend(loc="lower right", fontsize=10, frameon=False)
save(fig, "fig1_forbac_before_corrected")

# ---- Figure 2: budget for +2.5 points, before / corrected ----------------------------------------------------
b_mlcc = budget_for(mlcc)
b_old = [budget_for(old[t]) for t in TAGS]
b_new = [budget_for(new[f"forbac_{t}"]) for t in TAGS]
fig, ax = plt.subplots(figsize=(8.5, 3.6))
labels = ["MLCC"] + [f"FORBAC, α = {t}" for t in TAGS]
y = np.arange(4)[::-1]
ax.scatter([b_mlcc], [y[0]], s=90, color=OURS, zorder=3)
ax.text(b_mlcc + 0.3, y[0], f"{b_mlcc:.1f}", va="center", fontsize=11)
for yy, t, bo, bn in zip(y[1:], TAGS, b_old, b_new):
    ax.annotate("", (bn, yy), (bo, yy), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2))
    ax.scatter([bo], [yy], s=70, facecolor="white", edgecolor=FO[t], lw=1.8, zorder=3)
    ax.scatter([bn], [yy], s=90, color=FO[t], zorder=3)
    ax.text(bo + 0.3, yy + 0.18, f"{bo:.1f}", va="bottom", fontsize=10, color=MUTED)
    ax.text(bn - 0.3, yy + 0.18, f"{bn:.1f}", va="bottom", ha="right", fontsize=11)
ax.set_yticks(y, labels); ax.tick_params(axis="y", length=0)
ax.set(xlabel="money for +2.5 points of all-trip share (M€)", xlim=(0, 1.15 * max(b_old)), ylim=(-0.6, 3.6))
ax.scatter([], [], s=70, facecolor="white", edgecolor=INK2, label="before ($k$ fitted on Grenoble)")
ax.scatter([], [], s=90, color=INK2, label="corrected ($k$ from Paris)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=10, frameon=False)
save(fig, "fig2_budget_for_2p5_before_corrected")

# ---- values.tex ----------------------------------------------------------------------------------------------
TN = {"0.17": "Seventeen", "0.21": "TwentyOne", "0.25": "TwentyFive"}
f1 = lambda x: "never" if not np.isfinite(x) else f"{x:.1f}"
V = {"StartAll": f"{mlcc[0]:.1f}", "ShareComplete": f"{mlcc.max():.1f}", "PInf": f"{P_INF:.0f}",
     "CostF": f"{C_F:.0f}", "BDone": f"{B_DONE:.1f}", "BudMLCC": f"{b_mlcc:.1f}",
     "OursTen": f"{np.interp(10, B, mlcc):.1f}", "OursTwenty": f"{np.interp(20, B, mlcc):.1f}"}
for t, tn in TN.items():
    fo_new = new[f"forbac_{t}"].to_numpy()
    V.update({f"KOld{tn}": f"{1e3 * k_old[t]:.1f}", f"KNew{tn}": f"{1e3 * k_new[t]:.1f}",
              f"BudOld{tn}": f1(budget_for(old[t])), f"BudNew{tn}": f1(budget_for(fo_new)),
              f"RatioOld{tn}": f1(budget_for(old[t]) / b_mlcc), f"RatioNew{tn}": f1(budget_for(fo_new) / b_mlcc),
              f"TenOld{tn}": f1(np.interp(10, B, old[t])), f"TenNew{tn}": f1(np.interp(10, B, fo_new)),
              f"TwentyNew{tn}": f1(np.interp(20, B, fo_new)),
              f"DoneOld{tn}": f1(np.interp(B_DONE, B, old[t])), f"DoneNew{tn}": f1(np.interp(B_DONE, B, fo_new))})

# ---- Reconstruction of Alexandre's k (2026-12-09) -------------------------------------------------------------
# His three k satisfy k = -ln(1 - alpha * 8/47) / D with ONE D for all alpha. 8/47 = (0.11 - 0.03) / (0.50 - 0.03):
# Paris 2018 -> 2023 (3 % -> 11 % of trips), Paris ceiling 0.5. D = dU_Paris / rho; rho (Paris -> Grenoble) is his.
PP0, PP1, PPINF, DU_PAR = 0.03, 0.11, 0.50, 130.0          # Paris 2018, 2023, ceiling; 386 -> 516 km (assumed)
x_par = (PP1 - PP0) / (PPINF - PP0)
assert abs(x_par - 8 / 47) < 1e-12
g = {t: -math.log(1 - float(t) * x_par) for t in TAGS}
D_km = {t: g[t] / k_new[t] for t in TAGS}
assert max(D_km.values()) - min(D_km.values()) < 1e-9, D_km
D = D_km["0.21"]
k_par = {t: g[t] / DU_PAR for t in TAGS}                   # 1/km
RHO = DU_PAR / D
V.update({"XPar": "8/47", "DKm": f"{D:.3f}", "DM": f"{1000 * D:,.0f}".replace(",", "\\,"), "Rho": f"{RHO:.1f}",
          "DUPar": f"{DU_PAR:.0f}"})
for t, tn in TN.items():
    V.update({f"G{tn}": f"{g[t]:.4f}", f"Lane{tn}": f"{100 * float(t) * (PP1 - PP0):.2f}",
              f"KPar{tn}": f"{1e3 * k_par[t]:.3f}", f"KGreFull{tn}": f"{1e3 * k_new[t]:.3f}",
              f"DKm{tn}": f"{D_km[t]:.3f}"})

# Figure 3: Paris calibration -- the part of the 2018-2023 rise due to lanes, for each alpha
U = np.linspace(0, DU_PAR, 200)
fig, ax = plt.subplots(figsize=(8.6, 4.4))
ax.annotate("", (DU_PAR + 4, 100 * PP1), (DU_PAR + 4, 100 * PP0),
            arrowprops=dict(arrowstyle="<->", color=INK2, lw=1))
ax.text(DU_PAR + 7, 100 * (PP0 + PP1) / 2, "observed rise\n3 % → 11 %\n(all causes)", color=INK2, fontsize=10,
        va="center")
ax.scatter([0, DU_PAR], [100 * PP0, 100 * PP1], s=60, color=INK2, zorder=4)
ax.text(2, 100 * PP0 - 0.55, "2018", color=INK2, fontsize=10)
ax.text(DU_PAR - 2, 100 * PP1 + 0.3, "2023", color=INK2, fontsize=10, ha="right")
for t in TAGS:
    P = 100 * (PP0 + (PPINF - PP0) * (1 - np.exp(-k_par[t] * U)))
    ax.plot(U, P, color=FO[t], lw=2.4, label=f"α = {t}: lanes explain {100 * float(t) * (PP1 - PP0):.2f} points")
    ax.scatter([DU_PAR], [P[-1]], s=40, color=FO[t], zorder=4)
ax.set(xlabel="lanes added in Paris since 2018, $U$ (km)", ylabel="Paris, share of all trips\nmade by bike (%)",
       xlim=(0, DU_PAR + 40), ylim=(2, 12))
ax.legend(loc="upper left", fontsize=10, frameon=False)
save(fig, "fig3_paris_calibration")

# Figure 4: the check -- g(alpha) / k = the same D for the three alpha, and Paris k x rho = Grenoble k
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.2))
xs = np.arange(3)
axs[0].bar(xs - 0.2, [1e3 * k_par[t] for t in TAGS], 0.38, color="white", edgecolor=[FO[t] for t in TAGS], lw=2,
           label="$k^{Par}$ (Paris, $\\Delta U^{Par}$ = 130 km)")
axs[0].bar(xs + 0.2, [1e3 * k_new[t] for t in TAGS], 0.38, color=[FO[t] for t in TAGS], label="$k^{Gre}$ (Alexandre)")
for i, t in enumerate(TAGS):
    axs[0].text(i - 0.2, 1e3 * k_par[t] + 0.25, f"{1e3 * k_par[t]:.2f}", ha="center", fontsize=9)
    axs[0].text(i + 0.2, 1e3 * k_new[t] + 0.25, f"{1e3 * k_new[t]:.2f}", ha="center", fontsize=9)
axs[0].set_xticks(xs, [f"α = {t}" for t in TAGS])
axs[0].set(ylabel="$k$ ($10^{-3}$ per km)", ylim=(0, 13.5), title=f"Grenoble k = ρ × Paris k,  ρ = {RHO:.1f} for every α")
axs[0].legend(loc="upper left", fontsize=10, frameon=False)
axs[1].bar(xs, [D_km[t] for t in TAGS], 0.55, color=[FO[t] for t in TAGS])
for i, t in enumerate(TAGS):
    axs[1].text(i, D_km[t] + 0.08, f"{1000 * D_km[t]:,.1f} m", ha="center", fontsize=10)
axs[1].set_xticks(xs, [f"α = {t}" for t in TAGS])
axs[1].set(ylabel="$D=-\\ln(1-\\alpha\\cdot 8/47)\\,/\\,k^{Gre}$ (km)", ylim=(0, 4.6),
           title="the same D for the three α → one transfer factor")
for ax in axs:
    ax.grid(axis="x", visible=False)
save(fig, "fig4_k_reconstruction")

assert all(k.isalpha() for k in V)
SL.joinpath("values.tex").write_text("% Written by ../notebook/make_figures.py -- do not edit by hand\n"
                                     + "\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in V.items()) + "\n",
                                     encoding="utf-8")
print(pd.Series(V).to_string())
