import pandas as pd
from pathlib import Path

financial = pd.read_csv("data/templates/financial_performance.csv")
events = pd.read_csv("data/templates/appointments.csv")

financial["fiscal_year"] = pd.to_numeric(
    financial["fiscal_year"], errors="coerce"
)

events["announcement_date"] = pd.to_datetime(
    events["announcement_date"]
)

results = []

for _, event in events.iterrows():
    date = event["announcement_date"]
    brand = event["brand"]

    # Reporting periods: Burberry ends in March.
    if brand == "Burberry":
        period_start_month = 4
        period_start_day = 1
        period_end_month = 3
        period_end_day = 31
        reporting_basis = "April-March fiscal year"
    else:
        period_start_month = 1
        period_start_day = 1
        period_end_month = 12
        period_end_day = 31
        reporting_basis = "Calendar year"

    # Find the first reporting period that begins entirely
    # after the announcement date.
    candidate_years = range(date.year, date.year + 10)

    full_post_year = None

    for year in candidate_years:
        start = pd.Timestamp(
            year, period_start_month, period_start_day
        )

        if start > date:
            full_post_year = (
                year + 1 if brand == "Burberry" else year
            )
            break

    available = sorted(
        financial.loc[
            financial["brand"] == brand, "fiscal_year"
        ].dropna().astype(int).unique()
    )

    prior_years = [
        y for y in available if y < full_post_year
    ] if full_post_year else []

    post_years = [
        y for y in available if y >= full_post_year
    ] if full_post_year else []

    results.append({
        "event_id": event["event_id"],
        "brand": brand,
        "designer": event["designer"],
        "event_type": event["event_type"],
        "announcement_date": date.date(),
        "reporting_basis": reporting_basis,
        "first_full_post_event_year": full_post_year,
        "available_financial_years": ", ".join(map(str, available)),
        "available_pre_event_years": ", ".join(map(str, prior_years)),
        "available_full_post_event_years": ", ".join(map(str, post_years)),
       "has_any_later_financial_data": bool(post_years),
"has_target_post_event_year_data": (
    full_post_year in available
),
        "research_note": (
            "Annual results are descriptive and cannot isolate "
            "the creative director's contribution."
        )
    })

output = pd.DataFrame(results)

Path("reports").mkdir(exist_ok=True)

output.to_csv(
    "reports/financial_event_alignment.csv",
    index=False
)

print("\nFINANCIAL EVENT ALIGNMENT")
print(output.to_string(index=False))

print("\nSaved reports/financial_event_alignment.csv")
