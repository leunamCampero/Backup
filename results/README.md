# Results

Every file here is written by one notebook; re-running the notebook overwrites it with the same content.

| Folder | Written by | Main files |
|---|---|---|
| `lts_networks/<city>/<run>/` | 01 | `<city>_2017_2022_2026_SIMPLIFIED_metrics.csv` (full precision) and `.txt` (readable, used by step 3); `<year>/<city>_lts_<year>_SIMPLE.pkl` = simplified network (`networkx.Graph`, only Grenoble's are in git) |
| `calibration/` | 03 | `city_infrastructure_mode_panel.csv` (input panel), `weight_model_LOYO_CV.csv` (cross-validation of every weight × model), `city_model_parameters.csv` (α, β per city), `historical_fitted_predictions.csv`, `predictions_2026_all_models.csv`, `calibration_summary.txt` |
| `ga_vs_mlcc/uniform_cost/` | 04b | `summary.csv` (MLCC vs GA started from MLCC vs GA alone, 5 / 12.4 / 25 M€ at 636 €/m), `ga_history.csv` |
| `ga_vs_mlcc/` | 04 | `comparison.csv` (baseline / MLCC / GA), `ga_history.csv`, `mlcc_selected_edges.csv`, `ga_selected_edges.csv`, `mlcc_upgrades.csv` (order of the MLCC upgrades) |
| `mlcc_lookup/` | 05 | `grenoble_mlcc_lookup_1000.csv` (1000 budgets → network metrics), `grenoble_lookup_with_mode_share.csv` (+ predicted share), `budget_vs_*.csv`, `mlcc_response_magnitudes.csv` (gain per M€), `surrogate_*.csv` (smooth curves) |
| `order_of_magnitude/` | 06 | `order_of_magnitude_summary.csv` (budget and km for +2.5 / +5 / +10 points, both models), `harmonised_alpha_comparison.csv`, `k_*.csv` (calibrations of the first-order model), `mlcc_upgrade_log.csv` |
| `commute_to_all_purposes/` | 02b | `conversion_parameters.csv` (A, b of the conversion commuting → all trips, per city), `cross_section_emc2_vs_insee.csv` (37 surveys vs census), `all_purpose_bike_share_11_cities.csv` (2017–2022) |
| `fair_comparison_all_purposes/` | 06c | `piste_bande_km_11_cities.csv` (per axis / per side, 2017–2026), `lts_model_all_purposes.csv`, `first_order_k_all_purposes.csv`, `order_of_magnitude_all_purposes.csv`, `budget_to_share_all_purposes.csv` + `model_parameters_all_purposes.csv` (lookup tables on the all-purpose share) |
| `long_run_comparison/` | 06d | `budget_to_share_long_run.csv` (0–300 M€: ours A/B, first order, symmetric pairs α = 0.17/0.21/0.25), `long_run_key_numbers.csv`, `crossing_vs_alpha.csv`, `long_run_constants.csv`; the MLCC lookup continued to the complete network is `mlcc_lookup/grenoble_mlcc_lookup_extension_to_full.csv` |
| `uniform_cost_scenarios/` | 06e | `mlcc_upgrade_order.csv` (the MLCC sequence, cumulative cost under each cost model), `network_along_plan.csv` (N, C, I, LCC along it), `budget_to_share.csv` (0–300 M€: ours per cost model, FORBAC α = 0.17/0.21/0.25, LCC LTS 1), `key_numbers.csv`, `constants.csv`, `platform_unit_costs.csv` |
| `figures/<notebook>/` | 02, 02b, 06c, 06d, 06e | every figure of the notebook as PNG (style and saving: `cyclelts/figures.py`) |
| `lookup_tables_for_backcasting/` | 06b | `budget_to_share_all_models.csv` (cumulative budget in M€ → predicted share in %, one column per model: LTS/MLCC, harmonised, first-order), `model_parameters.csv` (k, P∞, α, cost of each column) |
| `backcasting/target_35pct/` | 07a | yearly plans and scenarios to reach 35 % in 2050 |
| `backcasting/co2_target/` | 07b | feasibility and cost per scenario, least-cost plan, cost vs CO₂ target |

## Main columns

* `normalized_network_length` (**N**) — cycling km (LTS 1–4) / reference km of the city.
* `weighted_lcc_normalized` (**C**) — weighted largest connected component (see `cyclelts/metrics.py`).
* `lcc_ltsT_km` — length of the largest connected network using only LTS ≤ T edges.
* `share` / `predicted_share` — two-wheeler commuting share as a **fraction** (0–0.5); `*_percent` / `*_pct` columns are in %.
* `budget_allocated_eur` — cumulative money made available; `actual_spent_eur` — money actually used by MLCC
  (it stops at the first street it cannot afford; the rest is carried over).

## Network files (`*.pkl`)

Python pickles of `networkx.Graph` objects. Each edge has `key`/`lts` (1–4, or 5 for car roads in 2026),
`distance` (metres), `geometry` (Shapely line), `facility_type`, and for LTS 5 the flags
`mandatory_upgrade_to_lts1`, `bicycle_prohibited`. Nodes have `x` (longitude) and `y` (latitude).
Load them with `cyclelts.config.load_simplified_graph(city, year)`. Only open pickle files from a source you trust.
