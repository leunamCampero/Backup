"""Kilometres of *pistes* + *bandes cyclables* of a network, counted two ways.

French cycling statistics (the colleagues' model, Paris open data "Linéaires
d'aménagement cyclable", amenagements-cyclables.fr, the national BNAC) count the
length of **each facility**: a street with a painted lane on both sides counts
twice, a two-way track along one side counts once. Our LTS networks instead
have **one edge per street axis**, so a street with two lanes counts once.

This module gives both numbers for one network:

``per_axis``  - km of edges whose LTS ``facility_type`` is a piste or a bande
                (simplified graph, what notebook 06 used);
``per_side``  - km of facilities read from the OSM tags of the *prepared*
                (unsimplified) graph, one count per side of the street:

* separate cycle ways (``highway=cycleway``, or a path/footway designated for
  bicycles and segregated) -> **piste**, counted once; a cycle way shared with
  pedestrians without separation (``segregated=no`` + ``foot=designated``) is a
  *voie verte* and is not counted;
* on-street tags, for each side (``cycleway:left`` / ``:right`` / ``:both`` /
  ``cycleway``): ``track`` / ``opposite_track`` -> piste, ``lane`` /
  ``opposite_lane`` -> bande. A plain ``cycleway=lane`` applies to both sides
  of a two-way street and to one side of a one-way street. ``separate`` is
  ignored (the separate way is already counted), as are bus and shared lanes.

The OSMnx graph has two directed edges for each two-way street; they are
counted once.
"""
from __future__ import annotations

import pandas as pd

from .config import load_pickle, run_dir, get_city, DEFAULT_RUN

#: LTS facility types counted as piste / bande (same mapping as notebook 06)
PISTE_TYPES = {"dedicated cycleway", "separated bike lane", "sidepath/separated path",
               "segregated shared-use path"}
BANDE_TYPES = {"painted bike lane"}

_PISTE_VALUES = {"track", "opposite_track"}
_BANDE_VALUES = {"lane", "opposite_lane"}


def _first(v):
    """OSMnx stores merged tags as lists: keep the first value, as a string."""
    if isinstance(v, (list, tuple)):
        v = v[0] if v else None
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)


def _is_true(v):
    return _first(v) in {"True", "yes", "true", "1", "-1"}


def _kind(value):
    if value in _PISTE_VALUES:
        return "piste"
    if value in _BANDE_VALUES:
        return "bande"
    return None


def edge_sides(d):
    """``{'piste': n, 'bande': m}``: number of facilities of each kind carried by one OSM way."""
    out = {"piste": 0, "bande": 0}
    hw = _first(d.get("highway"))
    bicycle = _first(d.get("bicycle"))
    segregated = _first(d.get("segregated"))
    foot = _first(d.get("foot"))
    if hw == "cycleway" or (hw in {"path", "footway", "pedestrian"} and bicycle == "designated"):
        # shared with pedestrians without separation = "voie verte", not a piste (French categories)
        shared = segregated == "no" and (hw != "cycleway" or foot in {"designated", "yes"})
        if hw == "cycleway" or segregated == "yes":
            if not shared:
                out["piste"] += 1
        return out
    both = _first(d.get("cycleway:both"))
    left, right = _first(d.get("cycleway:left")), _first(d.get("cycleway:right"))
    generic = _first(d.get("cycleway"))
    sides = []
    if both:
        sides += [both, both]
    else:
        if left:
            sides.append(left)
        if right:
            sides.append(right)
        if not left and not right and generic:
            oneway = _is_true(d.get("oneway"))
            sides += [generic] if (oneway or generic.startswith("opposite")) else [generic, generic]
    for s in sides:
        k = _kind(s)
        if k:
            out[k] += 1
    return out


def per_side_km(G):
    """km of piste and bande, one count per side, from a *prepared* (unsimplified) OSMnx graph."""
    seen = set()
    tot = {"piste": 0.0, "bande": 0.0}
    for u, v, d in G.edges(data=True):
        if int(d.get("key", d.get("lts", 0)) or 0) == 5:     # 2026 car-only planning layer
            continue
        ident = (min(u, v), max(u, v), str(d.get("osmid")), round(float(d.get("length", 0.0)), 1))
        if ident in seen:
            continue
        seen.add(ident)
        km = float(d.get("length", d.get("distance", 0.0))) / 1000.0
        for k, n in edge_sides(d).items():
            tot[k] += n * km
    return tot


def per_axis_km(H):
    """km of piste and bande from the LTS ``facility_type`` of a simplified graph (one count per axis)."""
    tot = {"piste": 0.0, "bande": 0.0}
    for _, _, d in H.edges(data=True):
        if int(d.get("key", d.get("lts", 0))) == 5:
            continue
        ft = str(d.get("facility_type"))
        km = float(d.get("distance", d.get("length", 0.0))) / 1000.0
        if ft in PISTE_TYPES:
            tot["piste"] += km
        elif ft in BANDE_TYPES:
            tot["bande"] += km
    return tot


def city_piste_bande(city, years, run=DEFAULT_RUN):
    """Table year x {piste, bande, piste_bande} km, per axis and per side, for one city.

    Needs the local network pickles of step 1 (only Grenoble's are in git; the
    other cities are rebuilt by notebook 01).
    """
    slug = get_city(city).slug
    rows = []
    for y in years:
        folder = run_dir(city, run) / str(y)
        simple = folder / f"{slug}_lts_{y}_SIMPLE.pkl"
        prepared = folder / f"{slug}_bike_{y}_prepared.pkl"
        if not simple.exists():
            continue
        ax = per_axis_km(load_pickle(simple))
        row = dict(city=get_city(city).name, year=y, piste_km_per_axis=ax["piste"], bande_km_per_axis=ax["bande"])
        if prepared.exists():
            sd = per_side_km(load_pickle(prepared))
            row.update(piste_km_per_side=sd["piste"], bande_km_per_side=sd["bande"])
        rows.append(row)
    out = pd.DataFrame(rows)
    out["piste_bande_km_per_axis"] = out.piste_km_per_axis + out.bande_km_per_axis
    if "piste_km_per_side" in out:
        out["piste_bande_km_per_side"] = out.piste_km_per_side + out.bande_km_per_side
    return out
