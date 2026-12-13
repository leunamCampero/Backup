# Methodology

This page summarises the method of each step. The code is in `cyclelts/`; each module's docstring repeats the
relevant part in more detail.

## 1. LTS networks (`cyclelts/lts.py`, `network.py`, `simplify.py`)

**Data.** For each city the OSMnx `bike` network inside the official commune boundary is downloaded from the
Overpass API. Historical years use Overpass "attic" queries (`[date:"YYYY-12-31T23:59:59Z"]`), so 2017–2022 are
the map as it was on 31 December of each year; 2026 is the current map. Steps (stairs) are removed.

**Facility type.** Each edge is assigned one facility type from its tags, in this order of priority:
steps · bicycle street (`cyclestreet`, `bicycle_road`) · shared street (`living_street`) · independent path ·
separated bike lane (`cycleway=track`) · dedicated cycleway / sidepath · segregated or non-segregated shared-use
path · pedestrian zone with bicycle access · painted bike lane · bikeable shoulder · shared-lane marking ·
shared bus lane · mixed traffic.

**Speed and lanes.** Highest tagged `maxspeed` (French codes such as `FR:zone30` are understood), else a default
per road class (e.g. residential 30 km/h, primary 50 km/h); `lanes` tag, else a default per class.

**Raw LTS score.**

| Facility | Rule |
|---|---|
| independent path | 0 |
| bicycle street, shared street, dedicated cycleway, segregated path | 1 |
| separated lane / sidepath | 1 if speed ≤ 60 and lanes ≤ 5, else 2 |
| shared-use path | 2 |
| pedestrian zone | 1 if speed ≤ 20, else 2 |
| painted lane | ≤ 50 km/h: 2 (≤ 3 lanes), 2.5 (≤ 5), 3 · ≤ 60: 3 · < 70: 4 · else 5 |
| shoulder | as painted lane, but 3–4 between 60 and 70 km/h and 4 above |
| shared-lane marking | max(2, mixed traffic) |
| shared bus lane | 2.5 (≤ 30 km/h, ≤ 2 lanes) · 3 (≤ 50, ≤ 3) · 4 |
| mixed traffic | 1 (≤ 20 km/h, ≤ 2 lanes) · 2 (≤ 30, ≤ 2) · 2.5 (≤ 40, ≤ 3) · 3 (≤ 50, ≤ 3) · 4 (≤ 70) · 5 |

The raw score is mapped to the four levels used everywhere: 0–1 → **LTS 1**, 2 → **LTS 2**, 2.5–3 → **LTS 3**,
4–5 → **LTS 4**. Only the largest weakly connected component is kept.

**LTS 5 (2026).** The OSMnx `drive` network is downloaded too; car edges whose OSM ways are not in the bike
network are added with LTS 5. They are flagged `bicycle_prohibited` (motorway, trunk, `bicycle=no/private`) or
`mandatory_upgrade_to_lts1` (≥ 50 km/h, ≥ 4 lanes, or primary/secondary/tertiary_link class, and not prohibited).

**Simplification.** Undirected graph; on parallel edges keep the worst LTS (shortest if tied); largest connected
component; repeatedly remove degree-2 nodes whose two edges have the same LTS, adding the lengths. The flags of LTS
5 edges are merged with a logical OR.

## 2. Infrastructure metrics (`cyclelts/metrics.py`)

For a city with yearly networks G_y and reference length L_ref = max_y (km of LTS 1–4 edges):

* N_y = km(LTS 1–4 of G_y) / L_ref
* LCC_t,y = km of the connected component with the most nodes in the sub-network {edges with LTS ≤ t}, t = 1..4
* C_y = Σ_t w_t · LCC_t,y / L_ref, with w_t = e^{−(t−1)} / Σ_s e^{−(s−1)} = 0.644, 0.237, 0.087, 0.032

## 3. Mode-share model (`cyclelts/mode_share.py`)

* Dependent variable: INSEE *Deux-roues total* share p_c,y (fraction), 11 cities × 2017–2022.
* Index: I = w_N · N + (1 − w_N) · C, w_N ∈ {0, 0.05, …, 1}.
* Model: p = 0.5 · logistic(α_c + β_c · I), fitted as a binomial GLM (fractional logit) on p / 0.5.
* Structures: pooled (α, β), city intercepts (α_c, β), city intercepts and slopes (α_c, β_c).
* Selection: leave-one-calendar-year-out cross-validation, RMSE in percentage points.
* Retained: city intercepts + common slope, w_N = 0.40 → α_Grenoble = −3.40675, β = 5.01498, CV RMSE 1.05 pp.

## 4–5. Investment optimisation (`cyclelts/optimization.py`)

* Decision: upgrade an eligible edge (LTS 2–5, not prohibited) directly to LTS 1.
* Cost: length × c(LTS). Step 4: c = 175 / 225 / 240 / 250 €/m; step 5: c = 200 / 415 / 590 / 750 €/m.
* Objective: predicted share with the Grenoble model, **with L_ref kept at its calibration value** (418.26 km).
* MLCC: (i) while the LTS-1 network has ≥ 2 components, upgrade the shortest physical path between the two
  longest; (ii) for γ = 2..5, take the longest LTS ≤ γ component that still contains non-LTS-1 edges, connect it to
  the main LTS-1 component by the shortest path, upgrade its edges by increasing distance from the connection
  point; stop at the first unaffordable edge.
* GA: binary chromosome over eligible edges; population 30, 30 generations, tournament size 3, uniform crossover
  0.85, bit-flip mutation 0.02, 2 elites + the best-so-far, random repair of over-budget plans, seed 42, MLCC plan
  in generation 0.
* Lookup table: 1000 equally spaced cumulative budgets from 0 to 0.5 · B_max (B_max = cost of upgrading every
  LTS 2–5 edge); MLCC is re-run from the previous state with the new money plus the unspent balance.

## 6. First-order comparison

P(u) = P0 + (P∞ − P0)(1 − e^{−k u}), u = added km of piste + bande (OSM facility classes mapped to French
categories), c = 400 €/m. k is calibrated three ways (ρ-transfer from Paris at equal share, generalised ρ on
2017–2022, direct Grenoble 2017→2022); the MLCC upgrades are converted to "new piste-equivalent km" (upgraded edges
that were not piste/bande before).

## 2b. Commuting → all-purpose bike share (`cyclelts/emc2.py`)

* All-purpose share: EMC² household surveys (Cerema atlas, 2015–2024), bike share of **trips** of residents 5+,
  density class "Grand centre urbain ville centre" (the central commune). Trips, not km, because the colleagues'
  CO₂ chain multiplies the share by the number of trips and the bike trip distance.
* Commuting share: INSEE `Vélo` of the same commune, census year = survey year (2022 for 2023–24 surveys;
  before 2017, two-wheelers × the 2017 bicycle/two-wheeler ratio).
* Cross-section of the 34 surveys with both shares ≥ 1 %: log(all) = log A + b log(commuting) →
  A = 0.564, b = 1.011 ± 0.081, R² 0.83, leave-one-city-out RMSE 1.28 pp.
* Per city: common b, A_c through the city's own survey point (pooled A for Paris, which has no EMC²).
  Grenoble: A = 0.595 (11.5 % of trips vs 18.7 % of commuters in 2020).

## 6c. Fair comparison on the all-purpose share

* **km.** piste + bande counted per side from the OSM tags of the unsimplified graph (`cyclelts/piste_bande.py`):
  separate cycleways once (unsegregated foot-shared ways = voie verte, excluded); `cycleway[:left|:right|:both]`
  = track/lane per side; `separate` ignored. Paris check: −10 % (2018) and −12 % (2023) vs the official 386 / 516 km.
  The per-axis count of notebook 06 double-counts `cycleway=separate` streets in 2026.
* **LTS model.** Route A: P_all = A_Gre · (v · P_2w)^b with v = Vélo / Deux-roues (Grenoble 2022, 0.967).
  Route B: same logit (city intercepts, w_N = 0.40, 50 % ceiling) refitted on the converted panel. LOYO CV RMSE
  0.69 (A) vs 0.62 (B) all-purpose pp; MLCC plans unchanged.
* **First-order model.** Same formulas as step 6, with Grenoble's all-purpose share 2017–2022 and per-side km;
  strict ρ at the year Grenoble had 11 % of trips (2019.4, interpolated within the OSM years).
* Comparison on budget (M€) → all-purpose share from the same 2026 start (13.58 %); lookup tables saved for
  backcasting in `results/fair_comparison_all_purposes/`.

## 4b. GA vs MLCC with the cost by target LTS

Every upgrade priced 636 €/m (two-way cycle track). For 5, 12.4 and 25 M€ the GA of step 4 (30 plans × 30
generations) is run started from the MLCC plan and without it. Started from MLCC it never finds a better plan;
alone it reaches 14.4 / 14.7 / 16.1 % of all trips against 16.4 / 18.2 / 19.7 % for MLCC, with a largest LTS 1
component of 70 / 77 / 116 km against 126 / 178 / 223 km.

## 6d. Long run and symmetric comparison

* **MLCC to the complete network.** The step-5 lookup is continued from its checkpoint (same step, 0.04 M€) up to
  B_max: every eligible street of Grenoble is LTS 1 after 53.1 M€ (I = 1.00); beyond, the network and our
  prediction no longer change. File `results/mlcc_lookup/grenoble_mlcc_lookup_extension_to_full.csv`.
* **As calibrated** (route A vs first order, generalised ρ, α = 0.174), up to 300 M€: ours plateaus at 25.0 % of
  trips; the first order reaches 25.0 % only after 144 M€ (359 km of new lanes per side). Physical bound of the lane
  input: lanes on both sides of every street, u_max = 2 L_ref − u_2026 = 733 km (293 M€), first order 33.1 % there.
  Route B (ceiling 50 % of trips, like P∞) plateaus at 35.4 % and is never overtaken before u_max.
* **Symmetric comparison** — five rules: same variable and start (P0 = 13.58 %); same potential (50 % of trips,
  ours in route-B form); same α acting on the response only (first order: k from Grenoble's 2017–2022 growth; ours:
  logistic slope b_α giving the same α·ΔP_obs over 2017–2022, intercept anchored at P0); same calibration data
  (Grenoble 2017–2022); physical bounds (I ≤ 1, u ≤ u_max). The 06c "harmonised" curve, which scaled our whole gain
  by α/α_LTS, also lowered our ceiling and is replaced by this construction.
* Results: +2.5 pp cost 8.8 / 6.1 / 4.6 M€ (ours) vs 21.0 / 17.4 / 14.6 M€ (first order) for α = 0.17 / 0.21 / 0.25;
  at network completion both give ≈ the same share (19.4 vs 19.6, 20.7 vs 20.7, 22.1 vs 21.9 %); the first order
  overtakes at 44–69 M€ for any α in 0.10–0.60, after ours has delivered 90 % of its gain (≈ 42 M€).

## 6e. Cost by target LTS (one price per metre)

* **Cost models.** A (until now): upgrade to LTS 1 priced by the LTS before the works, 200 / 415 / 590 / 750 €/m.
  B: priced by what is built; MLCC always targets LTS 1, so one price λ: 636 €/m (two-way cycle track, central),
  400 €/m (sensitivity) and 1 180 €/m (one-way track on each side), from the *Plateforme des coûts* of Réseau vélo et
  marche (2023 prices, € HT).
* **MLCC re-run** with an unlimited budget under A and B: the same 3 832 upgrades (229 km) in the same order, as
  MLCC chooses streets by length and stress only. The plan for a budget B is the longest affordable prefix of this
  sequence (MLCC's own stopping rule; within 0.2 pp of the incremental lookup of step 5 at every budget).
* **Comparison**: ours converted to all trips (route A, no α) vs FORBAC for α = 0.17 / 0.21 / 0.25 (k from
  Grenoble 2017–2022, 400 €/m of lane per side), same start 13.6 %.
* Results: network complete after 53.1 (A), 92, 146 and 270 M€ (λ = 400, 636, 1 180); +2.5 pp cost 1.35 (A), 1.65,
  2.6 and 4.8 M€ vs 21.0 / 17.4 / 14.6 M€ for FORBAC → 5.6–8.1× cheaper at 636 €/m (10.8–15.6× with A). FORBAC
  overtakes for good after 77–111 M€ (A) and 46–83 M€ (636 €/m), because our network has an end (25.0 % of trips)
  while FORBAC's lane input is unbounded and tends to 50 %.

## 7. Backcasting

Least-cost yearly allocation 2027–2050 on the lookup table, subject to an annual cap (2 M€), either for a 35 %
share in 2050 (07a, PCHIP response curves) or for a −10 % cumulative car-CO₂ target with discounting (07b, exact
dynamic programming on the 1000 lookup states; car share, distance and emission equations of the colleagues'
model documents, see `docs/references/README.md`).
