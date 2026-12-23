import pandas as pd
from pathlib import Path

DATA_FILE = "data/templates/search_interest.csv"
EVENT_FILE = "data/templates/appointments.csv"

data = pd.read_csv(DATA_FILE)
events = pd.read_csv(EVENT_FILE)

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])

data["month"] = data["date"].dt.to_period("M")
events["event_month"] = events["announcement_date"].dt.to_period("M")

windows = [6, 12, 18]
results = []

for _, event in events.iterrows():
    brand = event["brand"]
    subset = data[data["brand"] == brand].copy()

    for window in windows:
        pre = subset[
            (subset["month"] >= event["event_month"] - window)
            & (subset["month"] < event["event_month"])
        ]

        post = subset[
            (subset["month"] > event["event_month"])
            & (subset["month"] <= event["event_month"] + window)
        ]

        pre_mean = pre["trends_index"].mean()
        post_mean = post["trends_index"].mean()

        complete = len(pre) == window and len(post) == window

        if complete and pre_mean != 0:
            change = post_mean - pre_mean
            percentage_change = (change / pre_mean) * 100
            status = "Complete"
        else:
            change = None
            percentage_change = None
            status = "Insufficient observations"

        results.append({
            "event_id": event["event_id"],
            "brand": brand,
            "designer": event["designer"],
            "event_type": event["event_type"],
            "announcement_date": event["announcement_date"].date(),
            "window_months": window,
            "pre_mean": round(pre_mean, 2) if pd.notna(pre_mean) else None,
            "post_mean": round(post_mean, 2) if pd.notna(post_mean) else None,
            "change": round(change, 2) if change is not None else None,
            "percentage_change": round(percentage_change, 2)
                if percentage_change is not None else None,
            "pre_observations": len(pre),
            "post_observations": len(post),
            "status": status
        })

output = pd.DataFrame(results)

Path("reports").mkdir(exist_ok=True)
output.to_csv("reports/event_study_v2.csv", index=False)

print("\nEVENT STUDY V2")
print(output.to_string(index=False))

print("\nSAVED: reports/event_study_v2.csv")
