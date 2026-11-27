# amenagements-cyclables.fr — km of pistes and bandes (manual input, optional)

[amenagements-cyclables.fr](https://amenagements-cyclables.fr/fr/grenoble_38185/stats) (Geovélo) shows, for each
commune, the km of each type of cycling facility and their evolution. Its pages are drawn by JavaScript, so they
could not be downloaded automatically. Notebook `06c` compares our OpenStreetMap count of *pistes + bandes* with these
values **if** you copy them into `piste_bande_km_amenagements_cyclables.csv`:

| column | content |
|---|---|
| `city`, `insee` | commune (name as in `cyclelts/config.py`) and INSEE code |
| `year` | year of the value (end of year if the site shows a date) |
| `piste_km` | km of *pistes cyclables* shown by the site |
| `bande_km` | km of *bandes cyclables* shown by the site |
| `source_url`, `read_on` | page and date you read it (e.g. 2026-11-22) |

Leave a cell empty when the site has no value. Any city of the study can be added (URL pattern:
`https://amenagements-cyclables.fr/fr/<commune>_<insee>/stats`). Re-run notebook 06c: the values appear as squares on
figure `results/figures/06c_fair_comparison_all_purposes/1_piste_bande_km_11_cities.png`.

Note: the site counts each facility (a street with a lane on both sides counts twice), like our **per side** count.
