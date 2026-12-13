# Cycling networks, traffic stress and bike mode share in French cities

Does a **more comfortable and better connected cycling network** go together with **more people cycling to work**?
And if a city has a limited budget, **which streets should it improve first**?

This repository answers these questions for **11 French cities** (Angers, Annecy, Bordeaux, Chambéry, Grenoble,
Lyon, Nantes, Paris, Rennes, Strasbourg, Tours) with open data only:

* the street network comes from **OpenStreetMap**, including its history (the map as it was each year since 2017);
* commuting habits come from the French census (**INSEE**, 2006–2022).

Every street segment receives a **Level of Traffic Stress (LTS)** — from LTS 1, *comfortable for a child*, to LTS 4,
*only for confident cyclists*. The yearly networks are summarised by two numbers (size and low-stress connectivity),
linked to the observed share of two-wheeler commuters with a statistical model, and the model is then used to plan
investments in **Grenoble** up to 2050.

## The study in 7 steps

```
 OpenStreetMap ──► 1. LTS networks 2017-2026 ──► infrastructure metrics (N, C) ─┐
                                                                                ├─► 3. model: metrics → bike share
 INSEE census ───► 2. commuting mode shares 2006-2022 ──────────────────────────┘          │
                                                                                           ▼
            4. where to invest: MLCC heuristic vs genetic algorithm (Grenoble, one budget)
            5. lookup table: budget → network → predicted share (1000 budgets)
            6. order of magnitude vs a simple "km of cycle lanes" model
            7. backcasting 2026 → 2050: cheapest investment plan for a share or CO₂ target
```

| # | Notebook | Question | Run time* |
|---|---|---|---|
| 1 | [`01_build_lts_networks`](notebooks/01_build_lts_networks.ipynb) | How did each city's cycling network and its stress level evolve, 2017–2026? | 30 s (Grenoble, saved) · 2–10 min per city rebuilt offline from the shipped OSM data |
| 2 | [`02_insee_mode_shares`](notebooks/02_insee_mode_shares.ipynb) | What share of workers commute by bike, car, transit, foot? | 5 s (from the shipped INSEE extract) |
| 2b | [`02b_commute_vs_all_purposes`](notebooks/02b_commute_vs_all_purposes.ipynb) | How does the commuting bike share translate into the bike share of *all trips*? (EMC² surveys, 37 cities) | 5 s |
| 3 | [`03_infrastructure_vs_bike_share`](notebooks/03_infrastructure_vs_bike_share.ipynb) | Do better networks go with more cycling? What does it predict for 2026? | 20 s |
| 4 | [`04_mlcc_vs_genetic_algorithm`](notebooks/04_mlcc_vs_genetic_algorithm.ipynb) | With a given budget, which streets to upgrade? Greedy heuristic vs genetic algorithm | 13 min |
| 4b | [`04b_ga_vs_mlcc_uniform_cost`](notebooks/04b_ga_vs_mlcc_uniform_cost.ipynb) | Same comparison with the cost by target LTS (636 €/m everywhere), 3 budgets; GA started from MLCC and GA alone | 10 s (≈ 45 min to recompute, 6 runs in parallel) |
| 5 | [`05_mlcc_lookup_table`](notebooks/05_mlcc_lookup_table.ipynb) | For every budget from 0 to 39 M€: what network, what predicted share? | 40 s (5 min to rebuild) |
| 6 | [`06_order_of_magnitude_vs_first_order_model`](notebooks/06_order_of_magnitude_vs_first_order_model.ipynb) | Is the predicted effect of the same order of magnitude as a classic "km of lanes" model? | 10 s (5 min first time) |
| 6b | [`06b_lookup_tables_for_backcasting`](notebooks/06b_lookup_tables_for_backcasting.ipynb) | Beginner-friendly: calibrate the "km of lanes" model (k, ρ, α) step by step and save one budget → share table for every model, ready for a backcasting model | 10 s |
| 6c | [`06c_fair_comparison_all_purposes`](notebooks/06c_fair_comparison_all_purposes.ipynb) | Fair comparison: both models on the all-purpose share, piste + bande counted per side as official statistics | 5 s (2 min to recount the km) |
| 6d | [`06d_long_run_symmetric_comparison`](notebooks/06d_long_run_symmetric_comparison.ipynb) | MLCC continued to the complete network; both models up to 300 M€; symmetric comparison (same potential, α, history, start, physical bounds) | 10 s (≈ 30 min to recompute the lookup extension) |
| 6e | [`06e_uniform_cost_scenarios`](notebooks/06e_uniform_cost_scenarios.ipynb) | cost by target LTS: MLCC re-run with one price per metre (400 / 636 / 1 180 €/m, Réseau vélo et marche prices) vs cost by initial LTS; ours converted to all trips vs FORBAC for α = 0.17 / 0.21 / 0.25 | ≈ 15 min |
| 7a | [`07a_backcasting_2050_target_35pct`](notebooks/07a_backcasting_2050_target_35pct.ipynb) | Cheapest yearly plan to reach a 35 % bike share in 2050 | seconds |
| 7b | [`07b_backcasting_2050_co2_target`](notebooks/07b_backcasting_2050_co2_target.ipynb) | Cheapest yearly plan to cut cumulative car CO₂ by 10 % over 2027–2050 | 1 min |

\*on a standard laptop. Each notebook starts with a short explanation of its question, inputs and outputs.

## Main results

* **Calibration (step 3).** With one intercept per city and a common slope, the infrastructure index
  `I = 0.40·N + 0.60·C` explains the yearly two-wheeler share of the 11 cities with a cross-validated error of
  **1.05 percentage points** (66 city-years, 2017–2022). Grenoble's 2026 network predicts **22.8 %**
  (observed in 2022: 23.5 % two-wheelers, of which 22.7 % bicycles).
* **Where to invest (step 4).** With 25 % of the full upgrade cost (12.4 M€), the greedy **MLCC** plan
  (connect the low-stress islands, then grow outward) raises Grenoble's predicted share from 22.8 % to **34.8 %**;
  a genetic algorithm seeded with it finds no better plan in 30 generations.
* **Budget → share (step 5).** The first million euros brings about **+3.6 points per M€**, falling to about
  **+1 point per M€** over 10 M€ — connecting existing islands is by far the most effective spending.
* **Order of magnitude (step 6).** To gain +5 points, the LTS/MLCC model needs ~**3 M€**, while a first-order
  "km of piste + bande" model calibrated on Paris/Grenoble needs **32–40 M€**. The gap shrinks to a factor of
  2–4 once only the lane-attributable part of the growth is kept (harmonised comparison): the network model credits
  connectivity with effects the simpler model attributes to other factors.
* **Fair comparison (steps 2b, 6c).** INSEE measures *commuting*; the first-order model uses the share of *all trips*.
  Across 34 French city centres (EMC² surveys) the all-purpose share is proportional to the commuting share
  (≈ 0.56 ×; Grenoble 0.61 ×, 11.5 % of trips in 2020). On that common variable Grenoble's 2026 network gives
  **13.6 %** of all trips (22.8 % commuting two-wheelers). Re-fitting the model on all-purpose shares is not needed
  (same fit quality, same MLCC plans). With piste + bande counted per side, and both models recalibrated on all
  trips, +2.5 points of all trips cost **1.2 M€** (LTS/MLCC) vs **21–27 M€** (first-order; 12.7 M€ optimistic):
  the gap comes from how much of the growth each model credits to infrastructure (≈ 51 % vs 17–25 %), not
  from the choice of variable. Keeping only the lane part of our gain (α = 0.21) gives 9.3 M€.
* **Backcasting (step 7).** Reaching a **35 %** predicted share in 2050 needs about **16.4 M€** of cumulative
  investment (with at most 2 M€ per year). Cutting cumulative car CO₂ 2027–2050 by **10 %** through cycling
  infrastructure alone is only feasible in the optimistic car-substitution scenario (≈ 9.4 M€); in the
  intermediate scenario the maximum achievable cut is 9.3 %.

All numbers are **model predictions** (an association across cities and years, not a causal estimate) — see
*Limitations* below.

## Quick start

```bash
git clone https://github.com/leunamCampero/Backup.git
cd Backup
conda env create -f environment.yml      # creates the "cyclelts" environment (Python 3.11, OSMnx, …)
conda activate cyclelts
python -m ipykernel install --user --name cyclelts
jupyter lab notebooks/                    # or open the folder in VS Code
```

Run the notebooks in order. **Everything runs from this repository alone, without internet and without any other
file**:

* the raw OpenStreetMap data of the 11 cities (`data/osm_snapshots/`, 21 MB) — notebook 01 rebuilds every network
  from it (set `CITIES_TO_BUILD` to any list of cities);
* the INSEE rows of the studied communes (`data/insee_nav2a_extract/`, 0.2 MB) — notebook 02 recomputes the mode
  shares from it;
* the simplified Grenoble networks, the metrics of all 11 cities and the intermediate results, so steps 3–7 also run
  immediately on their own.

To download *new* OpenStreetMap data instead, give notebook 01 a new `RUN_NAME` (needs internet; public Overpass
servers can be slow — re-run the cell to resume).

The code can also be used directly:

```python
from cyclelts.config import grenoble_graph
from cyclelts.mode_share import GRENOBLE_MODEL

G = grenoble_graph(2026)                  # simplified Grenoble network (networkx Graph)
GRENOBLE_MODEL.share_of_graph(G)          # -> 22.82 (% predicted two-wheeler share)
```

## Repository layout

```
cyclelts/                 Python package with all the code (documented module by module)
  config.py               folders, list of cities, loading helpers
  overpass.py             robust OpenStreetMap downloads (retries, mirrors, historical dates)
  lts.py                  Level of Traffic Stress classifier (OSM tags → LTS)
  network.py              build the yearly network of a city (step 1)
  simplify.py             network simplification that keeps lengths and LTS
  metrics.py              network length and largest-connected-component metrics
  insee.py                INSEE census tables → mode shares (step 2)
  emc2.py                 EMC² all-purpose shares and the commuting → all-trips conversion (step 2b)
  piste_bande.py          km of pistes + bandes, per street axis and per side (step 6c)
  figures.py              common figure style; figures saved to results/figures/<notebook>/
  mode_share.py           capped-logit model infrastructure → bike share (step 3)
  optimization.py         MLCC heuristic, genetic algorithm, lookup table (steps 4-6)
  plotting.py             interactive Plotly maps
notebooks/                the 7 steps, to run in order
data/                     inputs: city boundaries, OSM snapshots, INSEE extract (see data/README.md)
results/                  every output, one folder per step (see results/README.md)
  figures/<notebook>/     the figures of the notebooks as PNG files
docs/                     methodology notes and references
Meetings/<DD_MM_YYYY>/    one folder per meeting: notebook/ (figures + numbers), figures/, slides/ (see Meetings/README.md)
extras/dos_category/      side study: "Degree of Separation" classification of the Grenoble network
```

## Key concepts

| Term | Meaning |
|---|---|
| **LTS** (Level of Traffic Stress) | 1 = comfortable for almost everybody (separated tracks, car-free paths, very calm streets) · 2 = most adults (painted lanes on 50 km/h streets, 30 km/h streets) · 3 = confident cyclists · 4 = only the "strong and fearless". Computed from OSM tags: facility type, speed limit, lanes. See [`docs/methodology.md`](docs/methodology.md). |
| **LTS 5** | Planning layer (2026 only): car roads with no cycling facility, candidates for an upgrade. Never counted as cycling network. |
| **N** — normalized network length | km of LTS 1–4 network / largest yearly km of that city. |
| **LCC** — largest connected component | the longest piece of network you can ride without exceeding a given LTS. |
| **C** — weighted LCC | LCC at LTS ≤ 1, 2, 3, 4 combined with weights 0.64 / 0.24 / 0.09 / 0.03, divided by the reference length. |
| **MLCC** | *Maximise the Largest Connected Component*: greedy plan that first links LTS 1 islands by shortest paths, then grows the LTS 1 network outward. |
| **GA** | Genetic algorithm: evolves a population of investment plans to maximise the predicted share. |
| **Backcasting** | Start from a target (e.g. 35 % in 2050) and find the cheapest path of yearly investments that reaches it. |

## Reproducibility

* Every number in `results/` was regenerated with the notebooks of this repository, and a fresh `git clone` was
  checked to reproduce the files exactly — including rebuilding the networks of all 11 cities offline from
  `data/osm_snapshots/` and the mode shares from `data/insee_nav2a_extract/`.
* The OpenStreetMap answers used for the published run (`fresh_2026-10-21`) are shipped, so rebuilding that run
  gives identical networks. A *new* run downloads fresh data, which can differ slightly because OSM's history is
  edited over time.
* Not stored in git (size), all re-creatable: the full national INSEE tables (~600 MB, see
  [`data/README.md`](data/README.md)), the network pickles of the 10 cities other than Grenoble (~1.5 GB, rebuilt
  by notebook 01 in a few minutes each) and intermediate graphs.

## Limitations

* The LTS is an **approximation from OSM tags**: OSM rarely records traffic volumes, parking, buffer widths or
  intersection design; when information is missing the more stressful value is used.
* The dependent variable is INSEE **"two-wheelers"** (bicycles + motorbikes) to have a consistent series since 2006;
  the bicycle-only share exists only from 2017.
* The model is an **association** across 11 cities × 6 years with a 50 % ceiling assumed, not a causal effect;
  2026 and later values are extrapolations.
* Upgrade costs (€/m) are scenario values, not engineering estimates for specific streets.

## Extras

[`extras/dos_category/`](extras/dos_category/README.md) classifies the same Grenoble networks by **Degree of
Separation** (Geovélo rules for French cycling facilities, `sql/*.sql`) instead of LTS. It is a side study and is
not used by steps 1–7.
