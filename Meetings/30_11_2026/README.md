# Meeting 30/11/2026 — cost by target LTS: one price per metre

**Slides:** [`slides/meeting_30_11_2026.pdf`](slides/meeting_30_11_2026.pdf) (full, 22 slides).
**Short version to share** (12 slides, for readers new to the idea):
[`slides/meeting_30_11_2026_short.pdf`](slides/meeting_30_11_2026_short.pdf). Method first (LTS, largest connected
component, mode-share model, the budget-constrained investment problem and its lookup table), then two results.
It uses the **cost by current → goal LTS** (200 / 415 / 590 / 750 €/m, the one retained), ours converted to all trips
with **no α**, against FORBAC for α = 0.17 / 0.21 / 0.25. Build: `python notebook/make_short_figures.py`, then
`pdflatex slides/meeting_30_11_2026_short.tex` (twice). The one-price-per-metre analysis below was not retained.

## Question

Until now MLCC priced an upgrade to LTS 1 by the stress level of the street *before* the works (200 / 415 / 590 /
750 €/m for LTS 2 / 3 / 4 / 5, average ≈ 232 €/m). In practice the price depends on what is *built* (a cycle track
costs the same on a street with a painted lane or with nothing). Since MLCC always targets LTS 1, a cost by target
LTS is one price per metre λ. Does MLCC keep its advantage?

## What was done (step `notebooks/06e_uniform_cost_scenarios.ipynb`)

* λ calibrated on the *Plateforme des coûts* of Réseau vélo et marche (2023 prices): **636 €/m** (two-way cycle
  track, central), 400 €/m (sensitivity) and 1 180 €/m (a one-way track on each side, 2 × 590).
* MLCC re-run with an unlimited budget under both cost models: **same streets, same order** (MLCC uses lengths and
  stress levels only; the cost decides where it stops).
* Compared: budget to complete the network, largest connected LTS 1 component, all-trip share against budget,
  budget for +2.5 points. Ours = commuting model **converted to all trips** (no α); FORBAC for α = 0.17 / 0.21 /
  0.25, k calibrated on Grenoble 2017–2022, 400 €/m per metre of lane per side.

The deck (22 slides) follows six steps, each with a worked example or a "how to read" note:

1. **Cost rule** (slides 4–6): old rule (by initial LTS) vs new rule (by **target** LTS, one price per metre),
   with a 100 m example and a side-by-side table.
2. **Price λ** (slide 7): French platform prices.
3. **MLCC re-run** (slides 8–10): why the order cannot change, the first 57 upgrades as an example, LCC₁ vs budget.
4. **Genetic algorithm** (slides 11–13): with the new cost the GA of step 04 still does not beat MLCC (step
   `notebooks/04b_ga_vs_mlcc_uniform_cost.ipynb`, 5 / 12.4 / 25 M€ at 636 €/m). Started from MLCC it never
   improves it; alone it stays 2–4 points of all trips below.
5. **Share models** (slides 14–16): ours (no α) and FORBAC (α = 0.17 / 0.21 / 0.25, with a +2.5 pp example).
6. **Budgets** (slides 17–19): first 40 M€, budget for +2.5 points, large budgets; slide 20 sums up every comparison.

## Rebuild

1. If needed, re-run `notebooks/06e_uniform_cost_scenarios.ipynb` (≈ 15 min) and `notebooks/04b_ga_vs_mlcc_uniform_cost.ipynb` (≈ 45 min).
2. Run `notebook/make_figures.ipynb` (10 s): six figures in `figures/`, numbers in `slides/values.tex`.
3. In `slides/`: `latexmk -pdf meeting_30_11_2026.tex`.
