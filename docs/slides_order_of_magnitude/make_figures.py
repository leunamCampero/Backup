"""Redraw the figures of notebooks/06_order_of_magnitude_vs_first_order_model.ipynb as PDF files for the slides.

The notebook draws interactive Plotly figures. This script draws the same curves with matplotlib, from the CSV
files the notebook saved in results/order_of_magnitude/ (plus the INSEE shares of step 2 and the Grenoble
metrics of step 1), so the slides always show the numbers of the last notebook run.

    python docs/slides_order_of_magnitude/make_figures.py      -> docs/slides_order_of_magnitude/figures/*.pdf
"""
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from cyclelts import config                       # noqa: E402
from cyclelts.mode_share import GRENOBLE_MODEL    # noqa: E402

OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
RES = config.ORDER_OF_MAGNITUDE_DIR

# Same constants as the notebook (section 0)
COST_EUR_PER_M = 400.0
P_INF = 0.50
K_PARIS = 2.3128785365068954e-07          # 1/m
L_PARIS_2023_M = 515_984.61
PARIS = dict(L0=386.0, P0=0.03, PT=0.11)
ALPHA_COLLEAGUE = ((1 - math.exp(-K_PARIS * (L_PARIS_2023_M - 1000 * PARIS["L0"])))
                   * (P_INF - PARIS["P0"]) / (PARIS["PT"] - PARIS["P0"]))           # = 0.174

KCOL = ["#d62728", "#ff7f0e", "#2ca02c"]
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3, "figure.figsize": (7.2, 4.2),
                     "axes.spines.top": False, "axes.spines.right": False, "legend.fontsize": 9})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf")
    plt.close(fig)
    print("wrote", OUT / f"{name}.pdf")


# ---- inputs -------------------------------------------------------------------------------------------------
insee = pd.read_csv(config.INSEE_SHARES_DIR / "grenoble_38185_modal_shares_2006_2022.csv", encoding="utf-8-sig")
moto = insee.loc[insee.Year.between(2017, 2019), "Deux-roues motorisé"].mean()
insee["bike"] = insee["Vélo"].where(insee["Vélo"].notna(), insee["Deux-roues total"] - moto)
summary = pd.read_csv(RES / "grenoble_piste_bande_vs_lts_by_year.csv", index_col=0)
curve = pd.read_csv(RES / "mlcc_curve_with_piste_bande_equivalent_km.csv")
ks = pd.read_csv(RES / "k_grenoble_rho_rule.csv")
K = dict(zip(ks.method, ks.k_per_km))                            # 1/km
B = curve.actual_spent_eur.values
P_mlcc = curve.predicted_share_percent.values
P0 = P_mlcc[0] / 100


def first_order(x_km, k):
    return P0 + (P_INF - P0) * (1 - np.exp(-k * np.asarray(x_km, float)))


# ---- 1. observed share --------------------------------------------------------------------------------------
fig, ax = plt.subplots()
ax.plot(insee.Year, insee["Deux-roues total"], "o-", label="Two-wheelers total (INSEE)")
est = insee["Vélo"].isna()
ax.plot(insee.Year, insee.bike, "s-", color="#2ca02c", label="Bicycle (INSEE from 2017, estimate before)")
ax.plot(insee.Year[est], insee.bike[est], "s", mfc="white", color="#2ca02c")
ax.axhline(11, ls=":", color="grey")
ax.text(2006, 11.3, "Paris 2023 share (11 %)", color="grey", fontsize=9)
ax.set(xlabel="Year", ylabel="Commuting mode share (%)", title="Grenoble commuting mode share")
ax.legend()
save(fig, "fig1_insee_share")

# ---- 2. network length by definition ------------------------------------------------------------------------
fig, ax = plt.subplots()
for col, name in [("piste_bande_km", "Piste + bande (first-order model)"), ("lts1_km", "LTS 1"),
                  ("lts1_2_km", "LTS 1 + 2"), ("lts1_4_km", "LTS 1-4 (all cycling)")]:
    ax.plot(summary.index, summary[col], "o-", label=name)
ax.set(xlabel="Year", ylabel="km (one count per street axis)", title="Grenoble - network length by definition")
ax.legend()
save(fig, "fig2_network_length")

# ---- 3 & 4. same axes ---------------------------------------------------------------------------------------
for name, xm, x_fo, xlabel, title in [
        ("fig3_share_vs_budget", B / 1e6, B / (COST_EUR_PER_M * 1000), "Spent budget (M€)",
         "Budget vs bike mode share (2026 start)"),
        ("fig4_share_vs_km", curve.cum_new_pb_km, curve.cum_new_pb_km, "Added piste + bande (equivalent) km",
         "New piste + bande km vs bike mode share")]:
    fig, ax = plt.subplots()
    ax.plot(xm, P_mlcc, color="black", lw=2.5, label="LTS / MLCC lookup")
    for c, (label, k) in zip(KCOL, K.items()):
        ax.plot(xm, 100 * first_order(x_fo, k), color=c, label=f"first-order, k {label}")
    ax.set(xlabel=xlabel, ylabel="Bike mode share (%)", title=title)
    ax.legend()
    save(fig, name)

# ---- 5. local k ---------------------------------------------------------------------------------------------
y = P_mlcc / 100
loc = pd.DataFrame({"x": curve.cum_new_pb_km, "g": -np.log(P_INF - y)}).groupby("x", as_index=False).g.max()
loc = loc[loc.x > 0]
k_loc = pd.Series(np.gradient(loc.g.values, loc.x.values)).rolling(25, center=True, min_periods=5).median()
fig, ax = plt.subplots()
ax.plot(loc.x, k_loc, color="black", label="local k of MLCC ($P^\\infty$ = 0.5)")
for c, (label, k) in zip(KCOL, K.items()):
    ax.axhline(k, ls="--", color=c, label=f"k {label}")
ax.set_yscale("log")
ax.set(xlabel="Added piste + bande equivalent km", ylabel="k (1/km)", title="Local k along the MLCC curve")
ax.legend()
save(fig, "fig5_local_k")

# ---- 6. harmonised ------------------------------------------------------------------------------------------
met = pd.read_csv(config.run_dir("Grenoble") / "grenoble_2017_2022_2026_SIMPLIFIED_metrics.csv").set_index("year")
logit = pd.Series(np.asarray(GRENOBLE_MODEL.share_from_metrics(met.normalized_network_length,
                                                                met.weighted_lcc_normalized)), index=met.index)
alpha_lts = (logit[2022] - logit[2017]) / (summary.loc[2022, "bike_share_pct"] - summary.loc[2017, "bike_share_pct"])
print(f"alpha_LTS = {alpha_lts:.3f}, alpha colleague = {ALPHA_COLLEAGUE:.3f}")
fig, ax = plt.subplots()
ax.plot(B / 1e6, P_mlcc, color="black", lw=2.5, label="MLCC (as in lookup)")
for a, ls in zip([ALPHA_COLLEAGUE, 0.21, 0.25], [":", "--", "-."]):
    ax.plot(B / 1e6, 100 * P0 + a / alpha_lts * (P_mlcc - 100 * P0), color="grey", ls=ls,
            label=f"MLCC, lane part only ($\\alpha$={a:.2f})")
for c, (label, k) in zip(KCOL, K.items()):
    ax.plot(B / 1e6, 100 * first_order(B / (COST_EUR_PER_M * 1000), k), color=c, label=f"first-order, k {label}")
ax.set(xlabel="Spent budget (M€)", ylabel="Bike mode share (%)",
       title="Harmonised: only the lane-driven part of the share")
fig.set_size_inches(7.2, 5.2)
ax.legend(ncol=2, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.15))
save(fig, "fig6_harmonised")
