import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

data = pd.read_csv("data/templates/search_interest.csv")
events = pd.read_csv("data/templates/appointments.csv")

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])

appointments = events[events["event_type"] == "appointment"]

fig, axes = plt.subplots(
    len(appointments), 1,
    figsize=(12, 4 * len(appointments))
)

if len(appointments) == 1:
    axes = [axes]

for ax, (_, event) in zip(axes, appointments.iterrows()):
    brand = event["brand"]
    date = event["announcement_date"]

    subset = data[data["brand"] == brand].copy()
    subset["months_from_event"] = (
        (subset["date"].dt.year - date.year) * 12
        + subset["date"].dt.month - date.month
    )

    subset = subset[subset["months_from_event"].between(-12, 12)]

    ax.plot(
        subset["months_from_event"],
        subset["trends_index"],
        marker="o"
    )

    ax.axvline(0, linestyle="--", color="red", alpha=0.7)
    ax.set_title(f"{brand} — {event['designer']}")
    ax.set_xlabel("Months from appointment announcement")
    ax.set_ylabel("Google Trends index")
    ax.grid(alpha=0.25)

fig.suptitle("Search Interest Around Creative Director Appointments")
fig.tight_layout()

Path("reports").mkdir(exist_ok=True)
fig.savefig("reports/event_study_charts.png", dpi=200)

print("Saved reports/event_study_charts.png")
