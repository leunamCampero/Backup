# MT-ITS 2027 paper (Transportation Research Procedia) — draft

**Draft PDF:** [`paper/trpro_mtits2027_campero.pdf`](paper/trpro_mtits2027_campero.pdf) — methodology and results only
(abstract, introduction and conclusions are placeholders). Limit: 8 pages including references.

```
MT-ITS_2027/
  notebook/make_paper_figures.ipynb   reads results/ -> figures, tables, numbers (15 s)
  figures/                            one plot per file, PDF (paper) + PNG 300 dpi
  paper/
    trpro_mtits2027_campero.tex       the paper (template TRPRO_MT-ITS 2027, file name = template rule)
    values.tex                        every number of the text (written by the notebook)
    tables/*.tex                      table bodies (written by the notebook)
    ecrc-fallback.tex                 stand-in for the missing ecrc.sty (see below)
    elsarticle.cls, *.bst, logos      copied unchanged from ../../TRPRO_MT-ITS 2027_latex_templates/
```

## Figure style

White background, text typeset by LaTeX (`text.usetex`, Times via `newtx`, like the template's `times` option),
8 pt labels / 7 pt ticks and legends. Each figure is drawn at its printed width (0.485 \textwidth = 78.6 mm), so it
is included at scale 1:1 and the font sizes are the real ones. Needs a LaTeX installation (MiKTeX) for the notebook.

## Build

1. Run `notebook/make_paper_figures.ipynb`.
2. In `paper/`: `latexmk -pdf trpro_mtits2027_campero.tex` (or pdflatex twice).

## Missing `ecrc.sty`

The conference template loads `ecrc.sty`, but the file is **not in the conference package** (neither in
`TRPRO_MT-ITS 2027_latex_templates/` nor in `Downloads/Templat_TRPRO_MT-ITS_2027.zip`). Get it from Elsevier
(https://www.elsevier.com/latex, "ecrc" package for Procedia) or from the organisers and copy it into `paper/`: the
paper then uses it automatically. Until then `ecrc-fallback.tex` imitates the Procedia page (192 × 262 mm, single
column) so that the page count is realistic, but **re-check the page count with the real `ecrc.sty`**.

## Page budget (with the stand-in layout)

Methodology + results + 5 references end in the middle of page 7: about 1.4 pages remain for abstract,
introduction, conclusions and the other references. One table (the cities) and seven figures, in pairs: map + cross-
validation, conversion + largest LTS 1 component vs budget, share vs budget + budget for +2.5 points (figures 5–7 come from
notebook `06e_uniform_cost_scenarios`: two cost models, ours converted to all trips vs FORBAC for 3 α). `fig4_grenoble_shares` is drawn but not used.

## Before submission

* Check the reference list (draft entries) and add the colleagues' lane-length model source.
* Corresponding e-mail: still the IFPEN address; change it if the "Independent Researcher" affiliation needs another.
* Final artwork file names must follow the template rule (`gr1.pdf`, `gr2.pdf`, …).
* Remove the placeholder "[… to be written.]" sections.
