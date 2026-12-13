# Meetings

One folder per meeting, named by its date **`DD_MM_YYYY`**. Every meeting folder has the same three sub-folders:

```
Meetings/
  README.md                this file
  _template/               empty meeting folder: copy it to start the next one
  23_11_2026/
    README.md              agenda, main numbers, how to rebuild
    notebook/              make_figures.ipynb : draws the figures and writes the numbers of the slides
    figures/               *.pdf (used by LaTeX) + *.png (quick preview)
    slides/                meeting_23_11_2026.tex / .pdf, values.tex (numbers), table_*.tex (tables)
```

## Rules that keep the folders tidy

1. **The notebook only reads results of the repository** (`results/`, `data/`): it never recomputes a model. If a
   result is wrong, fix the step notebook in `notebooks/`, re-run it, then re-run the meeting notebook.
2. **Every number on the slides comes from `slides/values.tex`**, written by the notebook (`\StartAll`, `\BudOursTwo`,
   …). Never type a result by hand in the `.tex` file: re-running the notebook then updates figures and numbers
   together.
3. Figures are saved as PDF (vector, sharp on the projector) and PNG (preview), with the style of
   `cyclelts/figures.py` (same colours as the step notebooks: blue = our model, orange = first-order model,
   green = EMC² / all trips).
4. A meeting folder is a **record**: once the meeting is over, do not edit it; start a new folder instead.

## Starting the next meeting (e.g. 30/11/2026)

1. Copy `_template/` to `30_11_2026/`.
2. Rename `slides/meeting_DD_MM_YYYY.tex` to `slides/meeting_30_11_2026.tex` and fill the title.
3. Write the figures in `notebook/make_figures.ipynb` (the setup cell already finds the repository and the
   meeting folder; copy figure cells from a previous meeting when useful).
4. Run the notebook, then in `slides/`: `latexmk -pdf meeting_30_11_2026.tex` (or `pdflatex` twice).

The LaTeX build files (`*.aux`, `*.log`, …) are ignored by git (`Meetings/.gitignore`); the PDF is kept.

Tip: `DD_MM_YYYY` folders sort by day, not by date, in a file explorer; this README lists the meetings in order.

## Meetings

| Date | Topic | Slides |
|---|---|---|
| 23/11/2026 | Fair comparison of the two bike-share models: commuting vs all trips (EMC²), km of lanes counted per side | [`23_11_2026/slides/meeting_23_11_2026.pdf`](23_11_2026/slides/meeting_23_11_2026.pdf) |
| 27/11/2026 | When the lane-length model overtakes ours: large budgets, network completion, fair comparison with the same rules | [`27_11_2026/slides/meeting_27_11_2026.pdf`](27_11_2026/slides/meeting_27_11_2026.pdf) |
| 30/11/2026 | Cost by target LTS (one price per metre, Réseau vélo et marche prices): MLCC re-run, ours converted to all trips vs FORBAC for 3 α | [`30_11_2026/slides/meeting_30_11_2026.pdf`](30_11_2026/slides/meeting_30_11_2026.pdf) |
| 06/12/2026 | FORBAC on the same footing as MLCC: average unit cost of the MLCC plan (232 €/m) and the same ceiling (25 %); FORBAC never overtakes MLCC | [`06_12_2026/slides/meeting_06_12_2026.pdf`](06_12_2026/slides/meeting_06_12_2026.pdf) |
| 08/12/2026 | FORBAC corrected: k transferred from Paris (author's values), curves stop at the complete network (53.1 M€); MLCC still above FORBAC at every budget, +2.5 points: 1.4 vs 5.0–7.5 M€ | [`08_12_2026/slides/meeting_08_12_2026.pdf`](08_12_2026/slides/meeting_08_12_2026.pdf) |
