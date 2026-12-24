import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

attention = pd.read_csv(
    ROOT / "reports/event_study_v41_summary.csv"
)

financial = pd.read_csv(
    ROOT / "reports/financial_event_impact.csv"
)

# Check that the source files contain the expected columns.
required_attention = [
    "event_id", "brand", "designer", "event_type",
    "window_months", "primary_level_p_BH",
    "primary_trend_p_BH", "primary_level_signal",
    "primary_trend_signal",
    "level_significant_in_sensitivity",
    "trend_significant_in_sensitivity",
    "significant_placebo_level",
    "significant_placebo_trend",
    "evidence_classification",
]

missing = set(required_attention) - set(attention.columns)
if missing:
    raise ValueError(f"Missing attention columns: {sorted(missing)}")

if attention.duplicated(
    ["event_id", "brand", "event_type", "window_months"]
).any():
    raise ValueError("Duplicate event/window rows in attention summary.")

# Keep the 12-month and 18-month results separately.
metrics = [
    "primary_level_p_BH",
    "primary_trend_p_BH",
    "primary_level_signal",
    "primary_trend_signal",
    "level_significant_in_sensitivity",
    "trend_significant_in_sensitivity",
    "significant_placebo_level",
    "significant_placebo_trend",
    "evidence_classification",
]

attention_wide = attention.pivot(
    index=["event_id", "brand", "event_type"],
    columns="window_months",
    values=metrics,
)

attention_wide.columns = [
    f"{metric}_{int(window)}m"
    for metric, window in attention_wide.columns
]

attention_wide = attention_wide.reset_index()

# Join the attention and financial evidence.
master = financial.merge(
    attention_wide,
    on=["event_id", "brand", "event_type"],
    how="left",
    validate="one_to_one",
)

# Make missing classifications explicit.
for window in ["12m", "18m"]:
    column = f"evidence_classification_{window}"
    master[column] = master[column].fillna(
        "No matching attention result"
    )

# Describe financial direction without implying causation.
def financial_direction(row):
    if not row["data_available"]:
        return "Insufficient financial data"

    values = [
        row["revenue_cagr_pct"],
        row["operating_profit_cagr_pct"],
        row["margin_change_pp"],
    ]

    if pd.isna(values).any():
        return "Incomplete financial measures"

    revenue_up, profit_up, margin_up = [v > 0 for v in values]

    if revenue_up and profit_up and margin_up:
        return "Revenue, profit and margin increased"
    elif revenue_up and not profit_up:
        return "Revenue increased; profit declined"
    elif not revenue_up and not profit_up:
        return "Revenue and profit declined"
    else:
        return "Mixed financial performance"

master["financial_direction"] = master.apply(
    financial_direction, axis=1
)

master["interpretation_limit"] = (
    "Descriptive association only; does not establish causation. "
    "Financial reporting scopes and profit definitions differ."
)

# Organise rows consistently.
master = master.sort_values(
    ["brand", "event_type", "announcement_date"]
).reset_index(drop=True)

output = ROOT / "reports/master_research_dataset.csv"
output.parent.mkdir(exist_ok=True)
master.to_csv(output, index=False)

print("\nMASTER RESEARCH DATASET")
print("Rows:", len(master))
print("Columns:", len(master.columns))

print("\nEVENT-LEVEL RESULTS")
display_columns = [
    "brand",
    "designer",
    "event_type",
    "evidence_classification_12m",
    "evidence_classification_18m",
    "primary_level_p_BH_12m",
    "primary_trend_p_BH_12m",
    "revenue_cagr_pct",
    "operating_profit_cagr_pct",
    "margin_change_pp",
    "financial_direction",
]

print(master[display_columns].to_string(index=False))

print(f"\nSaved: {output}")
