# Meeting 27/11/2026 — when does the lane-length model overtake ours?

**Slides:** [`slides/meeting_27_11_2026.pdf`](slides/meeting_27_11_2026.pdf) (17 slides + 2 backup).

Slides 6–10 explain α (what it is, where 0.17 / 0.21 / 0.25 / 0.51 come from) and what changed since 23/11: α no
longer multiplies our whole gain by α/0.51 (which also lowered our ceiling); it now sets the slope of our model as it
sets $k$ of theirs. Slide 9 works the recalibration out for α = 0.21 (history → target gain → slope in logit units →
intercept anchored at 13.6 % in 2026) next to the same recipe for $k$; slide 10 (figure 7) shows the curves against
the connectivity index. Slide 12 lists what is equal and what still differs, with a test of the cost per metre: priced at
400 €/m like lanes, our plan is still 1.5–2.3 times cheaper for +2.5 points, but the lane-length model overtakes
after ≈ 26–27 M€ (numbers from `results/long_run_comparison/flat_cost_sensitivity.csv`, step 06d).

**Extra slide:** [`slides/cost_assumptions.pdf`](slides/cost_assumptions.pdf) — the unit costs of both models
(numbers in `slides/cost_values.tex`, written by the last cell of the notebook).

## Question

With a large budget the lane-length (first-order) model predicts more cycling than our LTS / MLCC model. When, and
why? Is the comparison of 23/11 fair in the long run?

## Story of the slides

1. Our network has an end: MLCC makes every street of Grenoble LTS 1 after 53.1 M€.
2. Each model as calibrated, up to 300 M€: the lane-length model reaches our 25 % only at 144 M€ (359 km of new
   lanes); with the same 50 % ceiling, ours (35.4 %) is never overtaken.
3. Why: unlimited lane input, different ceilings, α applied to our whole curve but only to their speed.
4. Fair comparison with the same five rules (start, ceiling, α on the speed only, Grenoble 2017–2022 history,
   physical limits).
5. Result: same share when the network is complete (19.4 / 20.7 / 22.1 % vs 19.6 / 20.7 / 21.9 % for α = 0.17 /
   0.21 / 0.25); ours 2.4–3.2 times cheaper for +2.5 points; the lane-length model overtakes only around network
   completion (44–69 M€ for any α in 0.1–0.6), after ours has given 90 % of its gain.

## Rebuild

1. If needed, re-run `notebooks/06d_long_run_symmetric_comparison.ipynb` (writes `results/long_run_comparison/`).
2. Run `notebook/make_figures.ipynb` (10 s): five figures in `figures/`, numbers in `slides/values.tex`.
3. In `slides/`: `latexmk -pdf meeting_27_11_2026.tex`.
