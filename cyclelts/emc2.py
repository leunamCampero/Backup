"""All-purpose bike shares from the EMC² household travel surveys (Cerema).

Why
---
INSEE (step 2) measures how **employed people commute**. The colleagues'
first-order model (and its Paris calibration, 3 % -> 11 %) uses the bike share
of **all trips** (all purposes, all residents aged 5+). Commuting trips are
longer and more often made by bike in cycling cities, so the commuting share is
higher than the all-purpose share (Grenoble 2020: 18.7 % vs 11.5 %). Comparing the
two models fairly requires putting them on the same variable.

Data
----
The Cerema atlas https://emc2.cerema.fr/atlas ("Atlas des principaux indicateurs
des EMC² réalisées entre 2015 et 2024") is a uMap map
(https://umap.openstreetmap.fr/fr/map/resultats-emc2_1165805). Each layer is a
public GeoJSON file. The layer used here groups the residents of each survey by
the INSEE 2025 density class of their commune; the class **"Grand centre urbain
ville centre"** is the central commune of the survey area, i.e. the commune our
LTS networks cover. ``data/emc2_all_purposes/`` holds the attribute tables
(no geometry) of that layer and of the whole-survey-area layers, with numbers
converted from French text ("11.5%", "152 266") to floats.

Main columns: ``survey`` (ENQUETE), ``survey_year``, ``bike_trip_share_pct``
(*parts modales des déplacements*, Vélo), ``bike_km_share_pct`` (*parts modales
kilométriques*), ``bike_mean_trip_km``, ``respondents`` (people interviewed).

The conversion
--------------
For each survey city the INSEE commuting bike share of the same commune and
(closest available) census year is attached. The cross-section of cities gives

    all-purpose share = A * (commuting share) ** b          (fitted in logs)

``b`` (elasticity) is common to all cities; ``A`` can be the pooled value or a
city's own value (the line through its survey point). See notebook 02b.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

#: uMap map of the Cerema atlas and the layer of the density classes
UMAP_MAP = "https://umap.openstreetmap.fr/fr/map/resultats-emc2_1165805"
UMAP_DENSITY_LAYER = "d97dc5af-67b1-48c0-acde-2aa67f1bf16c"   # Grand centre urbain ville centre
VILLE_CENTRE = "Grand centre urbain ville centre"

#: EMC² survey name -> INSEE code of its central commune (checked against INSEE LIBGEO 2022)
SURVEY_COMMUNE = {
    "AMIENS": "80021", "ANGERS": "49007", "ANNECY": "74010", "ANNEMASSE": "74012", "ARRAS": "62041",
    "BELFORT": "90010", "BESANCON": "25056", "BORDEAUX": "33063", "BREST": "29019", "CAEN": "14118",
    "CHAMBERY": "73065", "CHERBOURG": "50129", "CLERMONT FERRAND": "63113", "CREIL": "60175",
    "DIJON": "21231", "DUNKERQUE": "59183", "GRENOBLE": "38185", "LE HAVRE": "76351", "LENS": "62498",
    "LILLE": "59350", "LYON": "69123", "MARSEILLE": "13055", "METZ": "57463", "NANTES": "44109",
    "NICE": "06088", "NIMES": "30189", "POITIERS": "86194", "REIMS": "51454", "RENNES": "35238",
    "ROUEN": "76540", "SAINT ETIENNE": "42218", "STRASBOURG": "67482", "TOULON": "83137",
    "TOULOUSE": "31555", "TOURS": "37261", "VALENCIENNES": "59606", "VANNES": "56260",
}

#: The 11 cities of the study -> EMC² survey (Paris has no EMC²: Ile-de-France runs its own EGT survey)
STUDY_SURVEY = {"Angers": "ANGERS", "Annecy": "ANNECY", "Bordeaux": "BORDEAUX", "Chambéry": "CHAMBERY",
                "Grenoble": "GRENOBLE", "Lyon": "LYON", "Nantes": "NANTES", "Paris": None,
                "Rennes": "RENNES", "Strasbourg": "STRASBOURG", "Tours": "TOURS"}

_RENAME = {"ENQUETE": "survey", "ANNEE": "survey_year", "name": "zone", "name_peri": "survey",
           "WEEKEND": "weekend_included", "pop": "population", "pop_5ans": "population_5plus",
           "menage": "households", "06_Velo": "bike_trip_share_pct", "km_06_Velo": "bike_km_share_pct",
           "distmoy_06_Velo": "bike_mean_trip_km", "distmed_06_Velo": "bike_median_trip_km",
           "01_VP cond": "car_driver_trip_share_pct", "02_VP pass": "car_passenger_trip_share_pct",
           "03_TCU": "urban_transit_trip_share_pct", "07_Marche": "walk_trip_share_pct",
           "05_2RM": "motorbike_trip_share_pct", "mob_moy": "trips_per_person_per_day",
           "distmoy_02_Travail": "work_trip_mean_km", "pop_enq": "respondents",
           "depla_decrit": "trips_described"}


def _number(v):
    """'11.5%' -> 11.5 ; '152 266' -> 152266.0 ; 0.75 -> 0.75 ; None -> nan."""
    if v is None:
        return np.nan
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[\s %]", "", str(v)).replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return np.nan


def tidy_layer(path):
    """Attribute table of one uMap GeoJSON layer, numbers as floats, main columns renamed."""
    with Path(path).open(encoding="utf-8") as f:
        layer = json.load(f)
    rows = []
    for feat in layer["features"]:
        p = feat["properties"]
        row = {}
        for k, v in p.items():
            key = _RENAME.get(k, k)
            row[key] = v if key in ("survey", "zone", "Perimetre", "name_d10") else _number(v)
        rows.append(row)
    out = pd.DataFrame(rows)
    out["survey_year"] = out["survey_year"].astype(int)
    return out


def load_ville_centre(folder):
    """The shipped table of the 'ville centre' rows (one row per survey)."""
    return pd.read_csv(Path(folder) / "emc2_ville_centre_2015_2024.csv", dtype={"insee": str})


def fit_power_law(commute_pct, all_purpose_pct):
    """OLS of log(all) = log(A) + b log(commute). Returns dict(A, b, r2, rmse_pp, n)."""
    x, y = np.log(np.asarray(commute_pct, float)), np.log(np.asarray(all_purpose_pct, float))
    b, logA = np.polyfit(x, y, 1)
    pred = logA + b * x
    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    rmse = np.sqrt(np.mean((np.exp(pred) - np.exp(y)) ** 2))
    resid_sd = np.sqrt(np.sum((y - pred) ** 2) / (len(x) - 2))
    se_b = resid_sd / np.sqrt(np.sum((x - x.mean()) ** 2))
    return dict(A=float(np.exp(logA)), b=float(b), se_b=float(se_b), r2=float(r2), rmse_pp=float(rmse),
                resid_sd_log=float(resid_sd), n=len(x))


def anchored_A(b, commute_pct, all_purpose_pct):
    """City-specific A: the curve of elasticity b through the city's own survey point."""
    return float(all_purpose_pct / commute_pct ** b)


def to_all_purposes(commute_pct, A, b):
    """Commuting bike share (%) -> all-purpose bike trip share (%)."""
    return A * np.asarray(commute_pct, float) ** b
