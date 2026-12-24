import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

DATA_PATH = Path("data/templates/financial_performance.csv")
EVENT_PATH = Path("data/templates/appointments.csv")
REPORT_DIR = Path("reports")

REPORT_DIR.mkdir(exist_ok=True)

# Load data
df = pd.read_csv(DATA_PATH)
events = pd.read_csv(EVENT_PATH)

# Check required columns
required = [
    "company", "brand", "fiscal_year", "revenue",
    "revenue_currency", "operating_profit",
    "operating_profit_currency", "operating_margin",
    "reporting_scope", "profit_measure"
]

missing = [c for c in required if c not in df.columns]
if missing:
    raise ValueError(f"Missing financial columns: {missing}")

# Convert numeric columns
for col in [
    "fiscal_year", "revenue",
    "operating_profit", "operating_margin"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df.duplicated(
    subset=["company", "brand", "fiscal_year"]
).any():
    raise ValueError("Duplicate company/brand/fiscal-year records found.")

if df[["revenue", "operating_profit", "operating_margin"]].isna().any().any():
    raise ValueError("Missing financial values found. Check the CSV.")

# Sort data before calculating growth
df = df.sort_values(["company", "brand", "fiscal_year"]).copy()

group_cols = ["company", "brand"]

# Year-on-year calculations within each reporting entity
df["revenue_growth_pct"] = (
    df.groupby(group_cols)["revenue"].pct_change() * 100
)

df["operating_profit_growth_pct"] = (
    df.groupby(group_cols)["operating_profit"].pct_change() * 100
)

df["margin_change_pp"] = (
    df.groupby(group_cols)["operating_margin"].diff()
)

df["financial_period_basis"] = np.where(
    df["company"].str.contains("Burberry", case=False, na=False),
    "Fiscal year ending in March",
    "Calendar year"
)

# Save full year-on-year analysis
df.to_csv(
    REPORT_DIR / "financial_yoy_analysis.csv",
    index=False
)

# Produce a concise summary
summary = (
    df.groupby(["company", "brand"], as_index=False)
    .agg(
        first_year=("fiscal_year", "min"),
        last_year=("fiscal_year", "max"),
        observations=("fiscal_year", "count"),
        latest_revenue=("revenue", "last"),
        latest_profit=("operating_profit", "last"),
        latest_margin=("operating_margin", "last"),
        currency=("revenue_currency", "last"),
        reporting_scope=("reporting_scope", "last"),
        profit_measure=("profit_measure", "last")
    )
)

summary.to_csv(
    REPORT_DIR / "financial_summary.csv",
    index=False
)

# Map announcements to the relevant financial reporting year.
events["announcement_date"] = pd.to_datetime(
    events["announcement_date"],
    errors="coerce"
)

timeline = []

for _, event in events.iterrows():
    date = event["announcement_date"]

    if pd.isna(date):
        continue

    # Burberry financial years end in March.
    if str(event["brand"]).lower() == "burberry":
        event_fy = date.year + 1 if date.month > 3 else date.year
        basis = "Burberry fiscal year ending in March"
    else:
        event_fy = date.year
        basis = "Calendar year"

    brand_data = df[df["brand"] == event["brand"]]

    available_years = sorted(
        brand_data["fiscal_year"].dropna().astype(int).unique()
    )

    before = [y for y in available_years if y < event_fy]
    at_or_after = [y for y in available_years if y >= event_fy]

    timeline.append({
        "event_id": event.get("event_id"),
        "brand": event["brand"],
        "designer": event.get("designer"),
        "event_type": event.get("event_type"),
        "announcement_date": date.date(),
        "mapped_financial_year": event_fy,
        "financial_period_basis": basis,
        "nearest_prior_available_year": max(before) if before else None,
        "first_available_year_at_or_after_event": (
            min(at_or_after) if at_or_after else None
        ),
        "financial_data_available": bool(available_years),
        "interpretation_note": (
            "Annual reporting periods may overlap pre- and post-appointment months. "
            "This is descriptive alignment, not a causal estimate."
        )
    })

timeline_df = pd.DataFrame(timeline)

timeline_df.to_csv(
    REPORT_DIR / "financial_event_timeline.csv",
    index=False
)

# Plot indexed revenue and operating margin separately for each brand.
# Each brand starts at 100 to show its own trajectory.
brands = sorted(df["brand"].dropna().unique())

for brand in brands:
    subset = df[df["brand"] == brand].sort_values("fiscal_year")

    if len(subset) < 2:
        continue

    indexed_revenue = (
        subset["revenue"] / subset["revenue"].iloc[0]
    ) * 100

    fig, axes = plt.subplots(2, 1, figsize=(9, 7))

    axes[0].plot(
        subset["fiscal_year"],
        indexed_revenue,
        marker="o"
    )
    axes[0].set_title(f"{brand}: Revenue index (first year = 100)")
    axes[0].set_ylabel("Revenue index")
    axes[0].set_xlabel("Financial year")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(
        subset["fiscal_year"],
        subset["operating_margin"],
        marker="o"
    )
    axes[1].set_title(f"{brand}: Operating margin")
    axes[1].set_ylabel("Margin (%)")
    axes[1].set_xlabel("Financial year")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()

    safe_name = (
        brand.lower()
        .replace(" ", "_")
        .replace(".", "")
    )

    fig.savefig(
        REPORT_DIR / f"financial_{safe_name}.png",
        dpi=160
    )
    plt.close(fig)

print("\nFINANCIAL YEAR-ON-YEAR ANALYSIS")
print(
    df[[
        "brand", "fiscal_year", "revenue",
        "operating_profit", "operating_margin",
        "revenue_growth_pct", "operating_profit_growth_pct",
        "margin_change_pp"
    ]].round(2).to_string(index=False)
)

print("\nFINANCIAL SUMMARY")
print(summary.to_string(index=False))

print("\nCREATIVE-DIRECTOR / FINANCIAL TIMELINE")
print(timeline_df.to_string(index=False))

print("\nREPORTS CREATED:")
for file in sorted(REPORT_DIR.glob("financial_*")):
    print(file)

print(REPORT_DIR / "financial_yoy_analysis.csv")
print(REPORT_DIR / "financial_summary.csv")
print(REPORT_DIR / "financial_event_timeline.csv")
