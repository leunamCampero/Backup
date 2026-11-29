"""One look for every figure, and one place to save them.

Every notebook calls :func:`use_style` once and :func:`save` for each figure::

    from cyclelts import figures as fg
    fg.use_style()
    fig, ax = plt.subplots()
    ...
    fg.save(fig, "02_insee_mode_shares", "bike_share_11_cities")
    # -> results/figures/02_insee_mode_shares/bike_share_11_cities.png

Design rules (kept simple on purpose):

* a fixed colour per *role*, never per rank: blue = bicycle / our LTS model,
  orange = two-wheelers / the FORBAC first-order (lane-length) model, aqua = third
  series, grey = context (other cities, reference lines);
* 11 cities are never 11 colours on one chart: use :func:`city_grid` (small
  multiples, one panel per city, the others in light grey behind);
* thin lines, light grid, no top/right frame, direct labels where they help.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from .config import FIGURES_DIR

# Categorical slots (validated colour-blind-safe order, light background)
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
MAGENTA, GREEN, VIOLET, RED = "#e87ba4", "#008300", "#6250d6", "#e34948"
SERIES = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]

# Neutrals
INK, INK_2, MUTED = "#0b0b0b", "#52514e", "#8a8984"
CONTEXT, GRID, SURFACE = "#d6d5cf", "#ebeae6", "#fcfcfb"

#: role -> colour, used by every notebook
ROLE = {"bike": BLUE, "two_wheelers": ORANGE, "lts": BLUE, "first_order": ORANGE,
        "emc2": AQUA, "context": CONTEXT, "reference": MUTED}


def use_style():
    """Apply the common matplotlib style."""
    plt.rcParams.update({
        "figure.figsize": (9, 5), "figure.dpi": 100, "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE, "axes.edgecolor": MUTED, "axes.labelcolor": INK_2,
        "axes.titlecolor": INK, "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.labelsize": 10,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.prop_cycle": plt.cycler(color=SERIES),
        "xtick.color": INK_2, "ytick.color": INK_2, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "lines.linewidth": 2, "lines.markersize": 5,
        "legend.frameon": False, "legend.fontsize": 9,
        "font.family": "sans-serif", "savefig.facecolor": SURFACE,
    })


def save(fig, notebook: str, name: str, dpi: int = 150) -> Path:
    """Save ``fig`` as ``results/figures/<notebook>/<name>.png`` and return the path."""
    path = FIGURES_DIR / notebook / f"{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path


def city_grid(n: int, ncols: int = 4, panel=(3.1, 2.3), sharey=True):
    """Small-multiples grid for ``n`` cities; unused panels are hidden. Returns (fig, list of axes)."""
    nrows = -(-n // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(panel[0] * ncols, panel[1] * nrows),
                             sharex=True, sharey=sharey, squeeze=False)
    flat = list(axes.ravel())
    for ax in flat[n:]:
        ax.set_visible(False)
    return fig, flat[:n]


def note(fig, text: str):
    """Small source / reading note under the figure."""
    fig.text(0.01, -0.02, text, ha="left", va="top", fontsize=8, color=MUTED, wrap=True)
