"""Shared setup for ECO346 Assignment 2 - FA24-BED-073 (focus: Austria)."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
WDI_URL, CTRY_URL, MPD_URL = (BASE + f for f in ("wdi_multi.csv", "countries.csv", "mpd2023.csv"))

FOCUS = "AUT"
COUNTRIES = ["AUT", "JOR", "MWI", "ARG", "MAR", "PAK"]   # focus first, Pakistan benchmark last
NAMES = {"AUT": "Austria", "JOR": "Jordan", "MWI": "Malawi",
         "ARG": "Argentina", "MAR": "Morocco", "PAK": "Pakistan"}
COLORS = {"AUT": "#d62728", "JOR": "#1f77b4", "MWI": "#2ca02c",
          "ARG": "#9467bd", "MAR": "#ff7f0e", "PAK": "#111111"}

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)
RESULTS = os.path.join(HERE, "results.json")

plt.rcParams.update({"svg.fonttype": "none", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False})

def save(fig, name):
    fig.savefig(os.path.join(FIG, name), format="svg", bbox_inches="tight")
    plt.close(fig)

def update_results(d):
    r = json.load(open(RESULTS)) if os.path.exists(RESULTS) else {}
    r.update(d)
    json.dump(r, open(RESULTS, "w"), indent=2)

INDICATORS = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross", "internet", "lfp_female", "fertility", "urban"]

def cross_section():
    """Latest non-missing value in 2019-2024 for each indicator; keep countries with all eight."""
    w = pd.read_csv(WDI_URL)
    w = w[(w.year >= 2019) & (w.year <= 2024)].sort_values(["iso3", "year"])
    latest = w.groupby("iso3")[INDICATORS].last()      # .last() skips NaN -> latest available value
    cs = latest.dropna()
    assert len(cs) == 137, f"expected 137 countries, got {len(cs)}"
    return cs

def panel():
    """Maddison 1950-2022, countries with gdppc in all 73 years, minus RUS/SUN/CSK/YUG."""
    m = pd.read_csv(MPD_URL)
    m = m[(m.year >= 1950) & (m.year <= 2022)]
    wide = m.pivot(index="year", columns="countrycode", values="gdppc")
    wide = wide.dropna(axis=1)
    wide = wide.drop(columns=[c for c in ["RUS", "SUN", "CSK", "YUG"] if c in wide.columns])
    assert wide.shape == (73, 141), f"expected 141 countries, got {wide.shape}"
    return wide
