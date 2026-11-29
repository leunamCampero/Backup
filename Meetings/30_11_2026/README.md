# Meeting 30/11/2026 — cost by target LTS: one price per metre

**Slides:** [`slides/meeting_30_11_2026.pdf`](slides/meeting_30_11_2026.pdf).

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

## Rebuild

1. If needed, re-run `notebooks/06e_uniform_cost_scenarios.ipynb` (≈ 15 min, writes `results/uniform_cost_scenarios/`).
2. Run `notebook/make_figures.ipynb` (10 s): five figures in `figures/`, numbers in `slides/values.tex`.
3. In `slides/`: `latexmk -pdf meeting_30_11_2026.tex`.
