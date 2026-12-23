import pandas as pd
from pathlib import Path

DATA = Path("data/templates/search_interest.csv")
EVENTS = Path("data/templates/appointments.csv")
OUTPUT = Path("reports/event_study_results.csv")

trends = pd.read_csv(DATA)
events = pd.read_csv(EVENTS)

trends["date"] = pd.to_datetime(trends["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])

results = []

for _, event in events.iterrows():
    brand = event["brand"]
    event_date = event["announcement_date"]

    if event["event_type"] != "appointment":
        continue

    brand_data = trends[trends["brand"] == brand].copy()
    brand_data["months_from_event"] = (
        (brand_data["date"].dt.year - event_date.year) * 12
        + brand_data["date"].dt.month - event_date.month
    )

    before = brand_data[
        brand_data["months_from_event"].between(-12, -1)
    ]["trends_index"]

    after = brand_data[
        brand_data["months_from_event"].between(1, 12)
    ]["trends_index"]

    if len(before) == 0 or len(after) == 0:
        continue

    results.append({
        "brand": brand,
        "designer": event["designer"],
        "announcement_date": event_date.date(),
        "pre_event_mean": before.mean(),
        "post_event_mean": after.mean(),
        "change": after.mean() - before.mean(),
        "percentage_change": (
            (after.mean() / before.mean() - 1) * 100
            if before.mean() != 0 else None
        ),
        "pre_observations": len(before),
        "post_observations": len(after)
    })

result = pd.DataFrame(results)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
result.to_csv(OUTPUT, index=False)

print(result.to_string(index=False))
print(f"\nSaved to {OUTPUT}")
