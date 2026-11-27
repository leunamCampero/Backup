# Meeting 23/11/2026 — a fair comparison of the two bike-share models

**Slides:** [`slides/meeting_23_11_2026.pdf`](slides/meeting_23_11_2026.pdf) (14 slides + 14 backup). Results slides 11–12 (figures 11–12): first order (generalised ρ, OSM
km) and ours at the same α = 0.17 / 0.21 / 0.25, plus ours converted and refitted. For the first order, α changes
k_Paris and the ρ rule carries it to Grenoble (P∞ = 50 %, 400 €/m kept). The older results slides (with the
scenario variants) are in the backup.

Story: *no recomputation, the new data readjusted four values* (slide 2) → (1) bike share of all trips: Grenoble's
EMC² data, where the 0.56 comes from (34 French cities, Grenoble uses its own 0.595), worked conversion, readjust vs
refit → (2) km per side → (3) worked recomputation of $k_{Gre}$ → (4) $\alpha$ → results. The data-source details
(atlas extraction, modal split, amenagements-cyclables.fr status: no values downloaded yet) are in the backup.

## Questions of the meeting

1. Our model is calibrated on **commuters** (INSEE); the colleagues' first-order model uses the share of **all
   trips**. Does that explain why our model predicts larger gains?
2. Are our km of *pistes + bandes* comparable with the official ones?

## Method (4 steps)

1. **Same variable** — EMC² household surveys (Cerema, 37 French city centres): all trips ≈ 0.56 × commuting.
2. **Our model on all trips** — convert its predictions (or refit it): is a recomputation needed?
3. **Same km** — count pistes + bandes per side, like official data; check on Paris.
4. **Their model on all trips** — recalibrate their efficiency k on Grenoble's all-trip share and per-side km.

Then compare budget (M€) → share of all trips, from the same 2026 start.

## Main numbers

| | |
|---|---|
| Grenoble 2020 | 18.7 % of commuters, **11.5 % of trips**, 7.8 % of km |
| Conversion (34 cities) | all trips = 0.56 × commuting^1.01, R² 0.83; Grenoble's own factor 0.59 |
| Grenoble 2026, our model | 22.8 % of commuters → **13.6 % of all trips** |
| Convert vs refit | error 0.69 vs 0.62 pp, 2026: 13.6 vs 14.2 % → no recomputation needed |
| Pistes + bandes, Grenoble | per side 100 → 113 km (2017–22); per street (old) 82 → 95 km |
| Paris check | per side −10 % (2018), −13 % (2023) vs official 386 / 516 km |
| First-order k | about halved (0.0010–0.0014 per km, was 0.0020–0.0025) |
| +2.5 points of all trips | ours **1.2 M€**; first order **12.7–27.2 M€**; ours, lane part only (α = 0.21) 9.3 M€ |
| Share of 2017–22 growth credited to infrastructure | ours 51 %, colleagues 17–25 % |

(The table is a summary; the exact values are in `slides/values.tex`.)

## Rebuild

1. Re-run, if needed, the step notebooks `notebooks/02b_commute_vs_all_purposes.ipynb` and
   `notebooks/06c_fair_comparison_all_purposes.ipynb`.
2. Run `notebook/make_figures.ipynb` (10 s): writes `figures/` and `slides/values.tex`, `slides/table_emc2.tex`.
3. In `slides/`: `latexmk -pdf meeting_23_11_2026.tex`.

## Open points (slide "For discussion")

* The colleagues' Paris share (11 % of trips, GPS study) is ~2× what our conversion gives (5.8 %).
* Which α (credit to infrastructure) to use for our model in the backcasting?
* Fill `data/amenagements_cyclables/piste_bande_km_amenagements_cyclables.csv` to validate the km beyond Paris.
