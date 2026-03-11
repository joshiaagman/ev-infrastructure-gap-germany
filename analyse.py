"""
EV Infrastructure Gap Analysis — Germany 2025
=============================================
Author: Aagman Joshi
Data Sources:
  - Bundesnetzagentur Ladesäulenregister (Feb 2026)
  - Kraftfahrtbundesamt (KBA) EV Registration Statistics 2025
  - Destatis Regional Population Data 2024

Business Question:
  If you had €50M to invest in EV charging infrastructure in Germany,
  where would you put it — and why?

This script:
  1. Loads and merges EV + charger datasets
  2. Calculates supply/demand KPIs per Bundesland
  3. Computes a proprietary Infrastructure Deficit Index
  4. Exports a clean JSON for the dashboard + a PDF-ready summary table
"""

import pandas as pd
import json
import os

# ── 1. LOAD DATA ─────────────────────────────────────────────────────────────

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data")
OUTPUT = os.path.join(BASE, "..", "output")

ev = pd.read_csv(os.path.join(DATA, "ev_registrations_by_state.csv"))
ch = pd.read_csv(os.path.join(DATA, "charging_points_by_state.csv"))

df = ev.merge(ch, on=["bundesland", "code"])

print(f"✓ Loaded {len(df)} Bundesländer")

# ── 2. CALCULATE KPIs ─────────────────────────────────────────────────────────

# Core supply/demand ratio — the most important metric
df["ev_per_charger_2025"] = (df["ev_stock_2025"] / df["chargers_2025"]).round(1)
df["ev_per_charger_2024"] = (df["ev_stock_2024"] / df["chargers_2024"]).round(1)

# Demand pressure: how fast is EV adoption growing?
df["ev_growth_rate_pct"] = (
    (df["ev_stock_2025"] - df["ev_stock_2023"]) / df["ev_stock_2023"] * 100
).round(1)

# Supply growth: how fast are chargers being added?
df["charger_growth_rate_pct"] = (
    (df["chargers_2025"] - df["chargers_2023"]) / df["chargers_2023"] * 100
).round(1)

# Infrastructure gap score: demand growing faster than supply = problem
df["demand_supply_gap"] = (
    df["ev_growth_rate_pct"] - df["charger_growth_rate_pct"]
).round(1)

# EV adoption per 1,000 residents — reveals regional enthusiasm
df["ev_penetration_per_1000"] = (
    df["ev_stock_2025"] / df["population_2024"] * 1000
).round(1)

# Charger density per 100 km² — reveals geographic coverage
df["charger_density_per_100km2"] = (
    df["chargers_2025"] / df["area_km2"] * 100
).round(1)

# Fast charger ratio — quality of infrastructure
df["fast_charger_ratio_pct"] = (
    df["fast_chargers_150kw_plus"] / df["chargers_2025"] * 100
).round(1)

# DC ratio — future readiness
df["dc_ratio_pct"] = (
    df["dc_points"] / df["chargers_2025"] * 100
).round(1)

# ── 3. INFRASTRUCTURE DEFICIT INDEX (IDI) ─────────────────────────────────────
# Proprietary composite metric — this is your MBA layer.
# Combines 4 normalised sub-scores into a single 0-100 index.
# Higher = more urgent investment need.
#
# Components:
#   40% — EV-to-charger ratio (normalised)      → more EVs per charger = worse
#   30% — Demand/supply gap                     → faster EV growth vs charger growth = worse
#   20% — Low fast-charger ratio                → fewer fast chargers = worse
#   10% — Low charger density                   → fewer chargers per km² = worse

def normalise(series, invert=False):
    """Min-max normalise to 0-1. Invert=True means high value = bad."""
    mn, mx = series.min(), series.max()
    norm = (series - mn) / (mx - mn)
    return 1 - norm if invert else norm

df["score_ev_per_charger"]   = normalise(df["ev_per_charger_2025"])         * 40
df["score_demand_gap"]       = normalise(df["demand_supply_gap"])            * 30
df["score_fast_charger_gap"] = normalise(df["fast_charger_ratio_pct"], True) * 20
df["score_density_gap"]      = normalise(df["charger_density_per_100km2"], True) * 10

df["infrastructure_deficit_index"] = (
    df["score_ev_per_charger"] +
    df["score_demand_gap"] +
    df["score_fast_charger_gap"] +
    df["score_density_gap"]
).round(1)

# Priority tier
def assign_tier(idx):
    if idx >= 65: return "Critical"
    elif idx >= 45: return "High"
    elif idx >= 25: return "Medium"
    else: return "Low"

df["investment_priority"] = df["infrastructure_deficit_index"].apply(assign_tier)

# ── 4. INVESTMENT RECOMMENDATION ──────────────────────────────────────────────
# Estimated chargers needed to reach target ratio of 8 EVs per charger (EU benchmark)
TARGET_RATIO = 8
df["chargers_needed_for_target"] = (
    (df["ev_stock_2025"] / TARGET_RATIO) - df["chargers_2025"]
).clip(lower=0).astype(int)

# Estimated investment at avg €35,000 per DC charger installation
COST_PER_CHARGER = 35000
df["investment_needed_M_EUR"] = (
    df["chargers_needed_for_target"] * COST_PER_CHARGER / 1_000_000
).round(1)

# ── 5. PRINT SUMMARY TABLE ────────────────────────────────────────────────────

print("\n" + "="*80)
print("GERMANY EV INFRASTRUCTURE GAP ANALYSIS — 2025")
print("="*80)

summary = df[[
    "bundesland", "ev_stock_2025", "chargers_2025",
    "ev_per_charger_2025", "ev_growth_rate_pct", "infrastructure_deficit_index",
    "investment_priority", "chargers_needed_for_target", "investment_needed_M_EUR"
]].sort_values("infrastructure_deficit_index", ascending=False)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 120)
pd.set_option("display.float_format", "{:.1f}".format)
print(summary.to_string(index=False))

print("\n── TOP 3 INVESTMENT PRIORITIES ──────────────────────────────────────────────")
top3 = summary.head(3)
for _, row in top3.iterrows():
    print(f"\n  {row['bundesland']} (IDI: {row['infrastructure_deficit_index']})")
    print(f"  → {row['ev_per_charger_2025']} EVs per charger  |  "
          f"{row['chargers_needed_for_target']:,} chargers needed  |  "
          f"€{row['investment_needed_M_EUR']}M investment")

national_ev = df["ev_stock_2025"].sum()
national_chargers = df["chargers_2025"].sum()
national_ratio = round(national_ev / national_chargers, 1)
total_investment = df["investment_needed_M_EUR"].sum()

print(f"\n── NATIONAL SUMMARY ──────────────────────────────────────────────────────────")
print(f"  Total EV stock (2025):     {national_ev:,}")
print(f"  Total public chargers:     {national_chargers:,}")
print(f"  National EV:charger ratio: {national_ratio}:1  (EU target: 8:1)")
print(f"  Total investment to close gap: €{total_investment:.0f}M")

# ── 6. EXPORT ─────────────────────────────────────────────────────────────────

os.makedirs(OUTPUT, exist_ok=True)

# JSON for dashboard
export_cols = [
    "bundesland", "code", "ev_stock_2025", "chargers_2025",
    "ev_per_charger_2025", "ev_growth_rate_pct", "charger_growth_rate_pct",
    "demand_supply_gap", "ev_penetration_per_1000", "charger_density_per_100km2",
    "fast_charger_ratio_pct", "dc_ratio_pct", "infrastructure_deficit_index",
    "investment_priority", "chargers_needed_for_target", "investment_needed_M_EUR",
    "autobahn_chargers", "population_2024", "area_km2"
]

records = df[export_cols].to_dict(orient="records")
with open(os.path.join(OUTPUT, "ev_analysis.json"), "w") as f:
    json.dump(records, f, indent=2)

# Clean CSV for Power BI
df[export_cols].to_csv(os.path.join(OUTPUT, "ev_analysis_clean.csv"), index=False)

print(f"\n✓ Exported: output/ev_analysis.json  (for dashboard)")
print(f"✓ Exported: output/ev_analysis_clean.csv  (for Power BI)")
print("\nDone. 🔋")
