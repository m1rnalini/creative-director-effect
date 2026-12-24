from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

APPOINTMENTS = ROOT / "data/templates/appointments.csv"
FINANCIALS = ROOT / "data/templates/financial_performance.csv"
TRENDS = ROOT / "data/templates/search_interest.csv"


def main():
    print("VALIDATING CREATIVE DIRECTOR EFFECT DATA\n")

    # 1. Appointments
    events = pd.read_csv(
        APPOINTMENTS,
        parse_dates=[
            "announcement_date",
            "effective_date",
            "first_runway_date",
        ],
    )

    assert events["event_id"].is_unique, "Duplicate event IDs found"
    assert events["brand"].notna().all(), "Missing brand names"
    assert events["announcement_date"].notna().all(), "Missing announcement dates"
    assert events["source_url"].notna().any(), "At least one source URL is required"

    print(f"Appointments: {len(events)} records")
    print(events[
        ["brand", "designer", "event_type", "announcement_date"]
    ].to_string(index=False))

    # 2. Financial performance
    financials = pd.read_csv(FINANCIALS)

    required_financial_columns = [
        "brand", "fiscal_year", "revenue",
        "operating_profit", "operating_margin",
        "revenue_currency", "operating_profit_currency",
    ]

    missing = set(required_financial_columns) - set(financials.columns)
    assert not missing, f"Missing financial columns: {sorted(missing)}"
    assert len(financials) > 0, "Financial dataset is empty"
    assert not financials.duplicated(
        ["brand", "fiscal_year"]
    ).any(), "Duplicate brand/fiscal-year records found"
    assert financials[
        ["brand", "fiscal_year", "revenue", "operating_profit"]
    ].notna().all().all(), "Missing required financial values"

    print(f"\nFinancial performance: {len(financials)} records")
    print("Brands:", ", ".join(sorted(financials["brand"].unique())))

    # 3. Google Trends
    trends = pd.read_csv(TRENDS, parse_dates=["date"])

    required_trend_columns = [
        "date", "brand", "query", "geo", "trends_index"
    ]

    missing = set(required_trend_columns) - set(trends.columns)
    assert not missing, f"Missing Trends columns: {sorted(missing)}"
    assert len(trends) > 0, "Search-interest dataset is empty"
    assert trends["trends_index"].between(0, 100).all(), (
        "Google Trends index must be between 0 and 100"
    )
    assert not trends.duplicated(
        ["date", "brand", "query", "geo"]
    ).any(), "Duplicate Trends observations found"

    print(f"\nGoogle Trends: {len(trends)} observations")
    print("Brands:", ", ".join(sorted(trends["brand"].unique())))
    print(
        "Coverage:",
        trends["date"].min().date(),
        "to",
        trends["date"].max().date(),
    )

    print("\nALL SOURCE DATA VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
