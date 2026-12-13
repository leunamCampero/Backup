# Meeting 08/12/2026 — FORBAC corrected: k transferred from Paris

Feedback of the FORBAC author: alpha (0.17 / 0.21 / 0.25) is the part of the 2018–2023 rise of cycling in **Paris**
due to the network, so it cannot be used to fit k on Grenoble's 2017–2022 history (what the 06/12 deck and the
paper did). k is now transferred from Paris by comparing the two networks and mode shares at that time:
k = 7.70e-6 / 9.55e-6 / 1.14e-5 per metre of lane (values given by the author). FORBAC curves stop at the budget
that completes the MLCC network (53.1 M€). Unchanged: P_max = 0.5, P_inf = 25 %, c_F = 232 €/m, MLCC.

The corrected curves are computed in `Papers/MT-ITS_2027/notebook/make_paper_figures.ipynb`
(`results/uniform_cost_scenarios/budget_to_share_forbac_matched.csv`).

Rebuild: `python Meetings/08_12_2026/notebook/make_figures.py`, then `pdflatex meeting_08_12_2026.tex` (twice) in `slides/`.

**2026-12-09 — how Alexandre's k is built (slides 4–6, figures 3–4).** His three values satisfy exactly
k = −ln(1 − α·8/47) / D with one D = 3 812.3 m for all α. 8/47 = (0.11 − 0.03)/(0.50 − 0.03): Paris 2018 → 2023
(3 % → 11 % of trips), Paris ceiling 50 %. So k_Grenoble = ρ · k_Paris(α) with ρ = ΔU_Paris / D ≈ 34.1 if
ΔU_Paris = 130 km (assumed). No Grenoble years are used; the formula of ρ is still to be obtained from Alexandre.
