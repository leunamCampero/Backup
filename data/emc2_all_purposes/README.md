# EMC² household travel surveys — all-purpose bike shares

Used by notebook `02b_commute_vs_all_purposes` (conversion of INSEE commuting shares to all-purpose shares) and
`06c_fair_comparison_all_purposes`.

## Source

Cerema, *Atlas des principaux indicateurs des EMC² réalisées entre 2015 et 2024*, https://emc2.cerema.fr/atlas.
The atlas is the uMap map https://umap.openstreetmap.fr/fr/map/resultats-emc2_1165805; every layer is a public
GeoJSON file `https://umap.openstreetmap.fr/fr/datalayer/1165805/<layer id>/`. Downloaded on 2026-11-22.

Shares are computed by Cerema on all trips of less than 100 km of residents aged 5 and over (internal to and in
exchange with the survey area); a trip has one main mode. See the notes of the atlas.

## Files

| file | content |
|---|---|
| `emc2_ville_centre_2015_2024.csv` | layer `d97dc5af-…` (density classes INSEE 2025), class **"Grand centre urbain ville centre"** = central commune of each survey; 37 surveys. Column `insee` added (code of the central commune, see `cyclelts/emc2.py`) |
| `emc2_whole_survey_area_2015_2024.csv` | the whole-survey-area layers (one row per survey, with `weekend_included`) |
| `insee_nav2a_extract_emc2_communes/NAV2A_<year>.csv` | complete INSEE NAV2A rows (2014–2022) of the 37 central communes, extracted from the raw tables with `cyclelts.insee.write_extract` |

Main columns (renamed from the atlas, numbers converted from French text): `survey`, `survey_year`, `zone`,
`population`, `respondents` (people interviewed), `bike_trip_share_pct` (*parts modales des déplacements*, Vélo),
`bike_km_share_pct` (*parts modales kilométriques*, Vélo), `bike_mean_trip_km`, `bike_median_trip_km`,
`work_trip_mean_km`, `trips_per_person_per_day`, and the other modes (`car_driver_trip_share_pct`, …). Columns
not renamed keep the atlas name (e.g. `km_03_TCU`, `distmoy_07_Loisirs`).

Our 11 cities: Angers 2022, Annecy 2017, Bordeaux 2021, Chambéry 2022, Grenoble 2020, Lyon 2015, Nantes 2015,
Rennes 2018, Strasbourg 2024, Tours 2019. **Paris has no EMC²** (Île-de-France runs its own EGT survey).

Check: Grenoble 2020 = 152 266 inhabitants, 1 971 people interviewed, bike 11.5 % of trips and 7.8 % of km —
identical to the atlas page.
