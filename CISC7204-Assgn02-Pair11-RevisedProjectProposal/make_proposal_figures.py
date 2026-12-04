# -*- coding: utf-8 -*-
"""
CISC7204 Assignment 02 - Revised Pair Project Proposal
Figures 3 / 4 / 4b / 5 generation script

Charts built with techniques covered in Assignment 02 Modules 04-05:
  - Figure 3  : Plotly Express line chart      (multi-year AQI trend)
  - Figure 4  : Plotly Express scatter + OLS   (AQI vs rate, coloured by Census region)
  - Figure 4b : per-region OLS slopes          (confounding check)
  - Figure 5  : seaborn heatmap                (AQI decile x Census region)

Inputs
  1. EPA AQS annual AQI by county, 2015-2020 (zip of csv, one per year)
     Download: https://aqs.epa.gov/aqsweb/airdata/annual_aqi_by_county_<year>.zip
  2. CDC WONDER underlying cause-of-death export (.xls that is really tab-separated text)

Outputs (written to OUT_DIR)
  fig3_aqi_trend_2015_2020.png
  fig4_scatter_by_region.png
  fig4b_scatter_region_slopes.png
  fig5_heatmap_decile_region.png
  merged_county_2015.csv      <- merged analysis dataset

Requirements
  pip install pandas numpy matplotlib seaborn plotly kaleido statsmodels fsspec
  (kaleido is needed for Plotly static image export; statsmodels for trendline="ols")

Usage
  python make_proposal_figures.py
  or edit the three paths below to match your own folders.
"""

import io
import os
import zipfile

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")            # headless backend, safe on Windows
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# ----------------------------------------------------------------------------
# Paths - change these to match your own machine
# ----------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# By default everything is resolved next to this script, so the folder is portable:
#   figures/
#     make_proposal_figures.py
#     data/aqi_2015.zip ... data/aqi_2020.zip
#     data/underlying_cause_death_respiratory.xls
# Override these three constants if you keep the data elsewhere.
EPA_DIR = os.path.join(SCRIPT_DIR, "data")          # folder holding aqi_2015.zip ... aqi_2020.zip
CDC_FILE = os.path.join(SCRIPT_DIR, "data", "underlying_cause_death_respiratory.xls")
OUT_DIR = SCRIPT_DIR

YEARS = [2015, 2016, 2017, 2018, 2019, 2020]
os.makedirs(OUT_DIR, exist_ok=True)

# ============================================================================
# A. Load EPA county-level AQI (2015-2020)
# ============================================================================
frames = []
for y in YEARS:
    zp = os.path.join(EPA_DIR, f"aqi_{y}.zip")
    with zipfile.ZipFile(zp) as z:
        name = [n for n in z.namelist() if n.endswith(".csv")][0]
        with z.open(name) as f:
            d = pd.read_csv(io.BytesIO(f.read()))
    d = d[["State", "County", "Year", "Median AQI", "90th Percentile AQI", "Days PM2.5"]].copy()
    d.columns = ["State", "County", "Year", "median_aqi", "p90_aqi", "days_pm25"]
    frames.append(d)

aq = pd.concat(frames, ignore_index=True)
aq = aq.dropna(subset=["median_aqi"])
aq["Year"] = aq["Year"].astype(int)
print("EPA rows:", len(aq), "| counties per year:", aq.groupby("Year").size().to_dict())

# ============================================================================
# B. Load CDC WONDER export and normalise county / state names
# ============================================================================
cdc = pd.read_csv(CDC_FILE, sep="\t", encoding="utf-8-sig", quotechar='"',
                  engine="python", dtype=str)
cdc.columns = [c.strip().strip('"').strip() for c in cdc.columns]
cdc = cdc.dropna(how="all")
print("CDC columns:", cdc.columns.tolist())

STATE_ABBR = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

# Column names vary slightly between WONDER exports - locate them defensively
county_col = [c for c in cdc.columns if "County" in c and "Code" not in c][0]
ccode_col = [c for c in cdc.columns if "County Code" in c][0]
rate_col = [c for c in cdc.columns if "Age Adjusted" in c][0]
deaths_col = [c for c in cdc.columns if c.strip().lower() == "deaths"][0]
pop_col = [c for c in cdc.columns if c.strip().lower() == "population"][0]
year_col = [c for c in cdc.columns if c.strip() == "Year"][0]

cser = cdc[county_col].astype("string")
mask = cser.fillna("").str.contains(",")          # keep real county rows, drop state totals
cdc, cser = cdc[mask], cser[mask]
cdc["County"] = cser.str.split(",").str[0].str.replace(" County", "", regex=False).str.strip()
cdc["abbr"] = cser.str.split(",").str[1].str.strip()
cdc["State"] = cdc["abbr"].map(STATE_ABBR)
cdc["fips"] = cdc[ccode_col].astype(str).str.strip('"').str.zfill(5)
cdc["aadr"] = pd.to_numeric(cdc[rate_col].astype(str).str.replace('"', ""), errors="coerce")
cdc["Deaths"] = pd.to_numeric(cdc[deaths_col], errors="coerce")
cdc["Population"] = pd.to_numeric(cdc[pop_col], errors="coerce")
cdc["Year"] = pd.to_numeric(cdc[year_col].astype(str).str.replace('"', ""), errors="coerce")
cdc = cdc.dropna(subset=["State", "County", "aadr"])
print("CDC rows:", len(cdc), "| years:", sorted(cdc["Year"].dropna().unique()))

# Census region lookup (used as the stratification variable in the revised proposal)
REGION = {
    "Northeast": ["Connecticut", "Maine", "Massachusetts", "New Hampshire", "Rhode Island",
                  "Vermont", "New Jersey", "New York", "Pennsylvania"],
    "Midwest": ["Illinois", "Indiana", "Michigan", "Ohio", "Wisconsin", "Iowa", "Kansas",
                "Minnesota", "Missouri", "Nebraska", "North Dakota", "South Dakota"],
    "South": ["Delaware", "District of Columbia", "Florida", "Georgia", "Maryland",
              "North Carolina", "South Carolina", "Virginia", "West Virginia", "Alabama",
              "Kentucky", "Mississippi", "Tennessee", "Arkansas", "Louisiana", "Oklahoma", "Texas"],
    "West": ["Arizona", "Colorado", "Idaho", "Montana", "Nevada", "New Mexico", "Utah",
             "Wyoming", "Alaska", "California", "Hawaii", "Oregon", "Washington"],
}
st2reg = {s: r for r, ss in REGION.items() for s in ss}

# ============================================================================
# C. Merge on State + County for 2015 and report correlations
# ============================================================================
aq15 = aq[aq["Year"] == 2015]
merged = aq15.merge(cdc[cdc["Year"] == 2015], on=["State", "County"], how="inner")
merged["region"] = merged["State"].map(st2reg)
merged = merged.dropna(subset=["region", "aadr"])

print("MERGED rows:", len(merged),
      "| counties:", merged[["State", "County"]].drop_duplicates().shape[0])
print("Overall r (median AQI vs AADR):", round(merged["median_aqi"].corr(merged["aadr"]), 4))
print(merged.groupby("region").apply(
    lambda g: pd.Series({"n": len(g),
                         "r": round(g["median_aqi"].corr(g["aadr"]), 3),
                         "mean_aadr": round(g["aadr"].mean(), 1),
                         "mean_aqi": round(g["median_aqi"].mean(), 1)}),
    include_groups=False).to_string())

merged.to_csv(os.path.join(OUT_DIR, "merged_county_2015.csv"), index=False)

# ============================================================================
# Figure 3 - Plotly Express line chart: AQI trend 2015-2020
# ============================================================================
tr = (aq.groupby("Year")
        .agg(mean_median=("median_aqi", "mean"),
             mean_p90=("p90_aqi", "mean"),
             n=("median_aqi", "size"))
        .reset_index())

tr_long = tr.melt(id_vars=["Year", "n"], value_vars=["mean_median", "mean_p90"],
                  var_name="metric", value_name="aqi")
tr_long["metric"] = tr_long["metric"].map({
    "mean_median": "Mean of county median AQI",
    "mean_p90": "Mean of county 90th-percentile AQI",
})

fig3 = px.line(tr_long, x="Year", y="aqi", color="metric", markers=True,
               labels={"aqi": "AQI value", "metric": ""},
               title="Figure 3. County-level AQI exposure, 2015-2020 (n = 800-1,050 counties per year)")
fig3.update_layout(width=900, height=460, template="plotly_white",
                   legend=dict(orientation="h", y=-0.18, x=0),
                   font=dict(size=12), title_font=dict(size=13))
fig3.write_image(os.path.join(OUT_DIR, "fig3_aqi_trend_2015_2020.png"), scale=2)
print("fig3 saved | yearly means:", tr.round(1).to_dict("records"))

# ============================================================================
# Figure 4 - Plotly Express scatter + OLS, coloured by Census region
# ============================================================================
m = merged.copy()
m["pop_size"] = np.clip(m["Population"], 2000, 400000)   # clamp so big counties don't dominate

fig4 = px.scatter(m, x="median_aqi", y="aadr", color="region", size="pop_size",
                  hover_name="County", trendline="ols", trendline_scope="overall",
                  labels={"median_aqi": "County median annual AQI",
                          "aadr": "Age-adjusted rate per 100,000",
                          "region": "Census region", "pop_size": "Population"},
                  title="Figure 4. AQI vs age-adjusted rate by Census region, 2015 (marker size = population)")
fig4.update_layout(width=900, height=480, template="plotly_white",
                   legend=dict(orientation="h", y=-0.16, x=0),
                   font=dict(size=12), title_font=dict(size=13))
fig4.write_image(os.path.join(OUT_DIR, "fig4_scatter_by_region.png"), scale=2)

# Figure 4b - one fitted line per region: shows the sign of the slope flipping
fig4b = px.scatter(m, x="median_aqi", y="aadr", color="region", size="pop_size",
                   hover_name="County", trendline="ols",
                   labels={"median_aqi": "County median annual AQI",
                           "aadr": "Age-adjusted rate per 100,000",
                           "region": "Census region", "pop_size": "Population"},
                   title="Figure 4b. Same data with a fitted line per Census region")
fig4b.update_layout(width=900, height=480, template="plotly_white",
                    legend=dict(orientation="h", y=-0.16, x=0),
                    font=dict(size=12), title_font=dict(size=13))
fig4b.write_image(os.path.join(OUT_DIR, "fig4b_scatter_region_slopes.png"), scale=2)
print("fig4 / fig4b saved")

# ============================================================================
# Figure 5 - seaborn heatmap: AQI decile x Census region
# ============================================================================
m["aqi_decile"] = pd.qcut(m["median_aqi"], 10, labels=[f"D{i}" for i in range(1, 11)])
piv = m.pivot_table(index="aqi_decile", columns="region", values="aadr",
                    aggfunc="mean", observed=True)
piv = piv[["Northeast", "Midwest", "South", "West"]]

sns.set_theme(style="white")
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
sns.heatmap(piv, annot=True, fmt=".0f", cmap="YlOrRd",
            cbar_kws={"label": "Mean age-adjusted rate"}, linewidths=.4, ax=ax)
ax.set_title("Figure 5. Mean age-adjusted rate by AQI decile and Census region, 2015", fontsize=12)
ax.set_xlabel("Census region")
ax.set_ylabel("County AQI decile (D1 = cleanest)")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "fig5_heatmap_decile_region.png"), dpi=150)
plt.close()
print("fig5 saved")
print(piv.round(0).to_string())
print("DONE")
