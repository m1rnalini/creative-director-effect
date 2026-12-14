from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
APPOINTMENTS = ROOT / "data/templates/appointments.csv"
FINANCIALS = ROOT / "data/templates/financial_metrics.csv"
TRENDS = ROOT / "data/templates/search_interest.csv"

def main():
    events = pd.read_csv(APPOINTMENTS, parse_dates=["announcement_date", "effective_date", "first_runway_date"])
    assert events["event_id"].is_unique, "event_id values must be unique"
    assert events["brand"].notna().all()
    assert events["announcement_date"].notna().all()
    assert events["source_url"].notna().any(), "At least one event should have a source URL"
    print(f"Events loaded: {len(events)}")
    print(events[["brand", "designer", "event_type", "announcement_date", "verification_status"]].to_string(index=False))

    for path in [FINANCIALS, TRENDS]:
        df = pd.read_csv(path)
        print(f"{path.name}: {len(df)} rows; columns={len(df.columns)}")
    print("\\nValidation passed. Empty templates are expected until you add financial and Trends exports.")

if __name__ == "__main__":
    main()
