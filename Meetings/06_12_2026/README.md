# Meeting 06/12/2026 — FORBAC with the same unit cost and ceiling as MLCC

FORBAC is now priced at the average unit cost of the MLCC plan (cost A, 232 €/m, was 400 €/m), and its ceiling
P_inf is the highest all-trip share of the MLCC lookup table (25 %, was 50 %); k is re-calibrated on Grenoble
2017–2022. MLCC is unchanged.

The matched FORBAC curves are computed in `Papers/MT-ITS_2027/notebook/make_paper_figures.ipynb`, which writes
`results/uniform_cost_scenarios/budget_to_share_forbac_matched.csv`. The "before" numbers come from notebook 06e.

Rebuild: `python Meetings/06_12_2026/notebook/make_figures.py`, then `pdflatex meeting_06_12_2026.tex` (twice) in `slides/`.
