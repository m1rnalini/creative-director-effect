import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

financial = pd.read_csv(
    ROOT / "data/templates/financial_performance.csv"
)

alignment = pd.read_csv(
    ROOT / "reports/financial_event_alignment.csv"
)

financial["fiscal_year"] = pd.to_numeric(
    financial["fiscal_year"]
).astype(int)

results = []

for _, event in alignment.iterrows():
    brand = event["brand"]
    post_year = int(event["first_full_post_event_year"])

    brand_data = financial[
        financial["brand"] == brand
    ].copy()

    pre_year = post_year - 2

    pre = brand_data[
        brand_data["fiscal_year"] == pre_year
    ]

    post = brand_data[
        brand_data["fiscal_year"] == post_year
    ]

    row = {
        "event_id": event["event_id"],
        "brand": brand,
        "designer": event["designer"],
        "event_type": event["event_type"],
        "announcement_date": event["announcement_date"],
        "pre_event_year": pre_year,
        "first_full_post_event_year": post_year,
        "data_available": not pre.empty and not post.empty,
    }

    if not pre.empty and not post.empty:
        pre = pre.iloc[0]
        post = post.iloc[0]

        row.update({
            "currency": post["revenue_currency"],
            "reporting_scope": post["reporting_scope"],
            "profit_measure": post["profit_measure"],
            "pre_revenue": pre["revenue"],
            "post_revenue": post["revenue"],
            "revenue_growth_pct": round(
    (post["revenue"] / pre["revenue"] - 1) * 100, 2
),
"revenue_cagr_pct": round(
    ((post["revenue"] / pre["revenue"]) ** 0.5 - 1) * 100, 2
),
            "pre_operating_profit": pre["operating_profit"],
            "post_operating_profit": post["operating_profit"],
            "operating_profit_growth_pct": round(
    (post["operating_profit"] /
     pre["operating_profit"] - 1) * 100, 2
) if pre["operating_profit"] != 0 else None,
"operating_profit_cagr_pct": round(
    ((post["operating_profit"] /
      pre["operating_profit"]) ** 0.5 - 1) * 100, 2
) if pre["operating_profit"] > 0 else None,
            "pre_margin": pre["operating_margin"],
            "post_margin": post["operating_margin"],
            "margin_change_pp": round(
                post["operating_margin"] -
                pre["operating_margin"], 2
            ),
        })

    else:
        row["research_note"] = (
            "First full post-event financial year is not yet available."
        )

    results.append(row)

output = pd.DataFrame(results)

output_path = ROOT / "reports/financial_event_impact.csv"
output.to_csv(output_path, index=False)

print("\nFINANCIAL EVENT IMPACT ANALYSIS")
print(output.to_string(index=False))
print(f"\nSaved: {output_path}")
