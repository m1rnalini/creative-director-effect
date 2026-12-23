import numpy as np
import pandas as pd
from pathlib import Path

DATA_FILE = "data/templates/search_interest.csv"
EVENT_FILE = "data/templates/appointments.csv"
BENCHMARK_BRAND = "Dior"
WINDOWS = [6, 12, 18]

data = pd.read_csv(DATA_FILE)
events = pd.read_csv(EVENT_FILE)

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])

data["month"] = data["date"].dt.to_period("M")
events["event_month"] = events["announcement_date"].dt.to_period("M")

# Seasonal adjustment: remove each brand's typical calendar-month pattern.
# This is exploratory and uses the full observed series.
data["calendar_month"] = data["date"].dt.month

seasonal = (
    data.groupby(["brand", "calendar_month"])["trends_index"]
    .median()
    .rename("seasonal_median")
    .reset_index()
)

data = data.merge(seasonal, on=["brand", "calendar_month"], how="left")

brand_medians = data.groupby("brand")["trends_index"].median()
brand_stds = data.groupby("brand")["trends_index"].std()

data["adjusted_index"] = (
    data["trends_index"]
    - data["seasonal_median"]
    + data["brand"].map(brand_medians)
)

data["adjusted_z"] = (
    data["adjusted_index"] - data["brand"].map(brand_medians)
) / data["brand"].map(brand_stds)

results = []
benchmark_results = []

def get_months(brand, start, end):
    return data[
        (data["brand"] == brand)
        & (data["month"] >= start)
        & (data["month"] <= end)
    ].sort_values("month").copy()

for _, event in events.iterrows():
    brand = event["brand"]
    event_month = event["event_month"]

    for window in WINDOWS:
        pre = get_months(
            brand,
            event_month - window,
            event_month - 1
        )

        post = get_months(
            brand,
            event_month + 1,
            event_month + window
        )

        complete = len(pre) == window and len(post) == window

        row = {
            "event_id": event["event_id"],
            "brand": brand,
            "designer": event["designer"],
            "event_type": event["event_type"],
            "announcement_date": event["announcement_date"].date(),
            "window_months": window,
            "pre_observations": len(pre),
            "post_observations": len(post),
            "status": "Complete" if complete else "Insufficient observations"
        }

        if complete:
            # Original raw-index comparison
            raw_pre = pre["trends_index"].mean()
            raw_post = post["trends_index"].mean()

            row["raw_pre_mean"] = round(raw_pre, 2)
            row["raw_post_mean"] = round(raw_post, 2)
            row["raw_percentage_change"] = (
                round((raw_post - raw_pre) / raw_pre * 100, 2)
                if raw_pre != 0 else None
            )

            # Seasonally adjusted comparison
            adjusted_pre = pre["adjusted_index"].mean()
            adjusted_post = post["adjusted_index"].mean()

            row["adjusted_pre_mean"] = round(adjusted_pre, 2)
            row["adjusted_post_mean"] = round(adjusted_post, 2)
            row["adjusted_change"] = round(
                adjusted_post - adjusted_pre, 2
            )

            z_pre = pre["adjusted_z"].mean()
            z_post = post["adjusted_z"].mean()

            row["pre_mean_z"] = round(z_pre, 3)
            row["post_mean_z"] = round(z_post, 3)
            row["z_score_change"] = round(z_post - z_pre, 3)

            # Linear pre-event trend, extrapolated into post-event period
            x_pre = np.arange(-window, 0)
            y_pre = pre["adjusted_index"].to_numpy()

            slope, intercept = np.polyfit(x_pre, y_pre, 1)

            x_post = np.arange(1, window + 1)
            predicted_post = intercept + slope * x_post
            predicted_mean = predicted_post.mean()

            row["pre_event_slope_per_month"] = round(slope, 3)
            row["predicted_post_mean"] = round(predicted_mean, 2)
            row["actual_minus_trend_prediction"] = round(
                adjusted_post - predicted_mean, 2
            )

            # Dior is a descriptive benchmark, not a clean control group.
            benchmark = get_months(
                BENCHMARK_BRAND,
                event_month - window,
                event_month + window
            )

            benchmark_pre = benchmark[
                benchmark["month"] < event_month
            ]
            benchmark_post = benchmark[
                benchmark["month"] > event_month
            ]

            benchmark_complete = (
                len(benchmark_pre) == window
                and len(benchmark_post) == window
            )

            if benchmark_complete:
                benchmark_delta = (
                    benchmark_post["adjusted_z"].mean()
                    - benchmark_pre["adjusted_z"].mean()
                )

                benchmark_results.append({
                    "event_id": event["event_id"],
                    "brand": brand,
                    "event_type": event["event_type"],
                    "window_months": window,
                    "brand_z_change": round(z_post - z_pre, 3),
                    "dior_z_change_same_period": round(benchmark_delta, 3),
                    "difference_vs_dior_benchmark": round(
                        (z_post - z_pre) - benchmark_delta, 3
                    ),
                    "benchmark_warning": (
                        "Dior is not an untreated control; "
                        "interpret as exploratory comparison only."
                    )
                })

        else:
            for column in [
                "raw_pre_mean", "raw_post_mean",
                "raw_percentage_change", "adjusted_pre_mean",
                "adjusted_post_mean", "adjusted_change",
                "pre_mean_z", "post_mean_z", "z_score_change",
                "pre_event_slope_per_month", "predicted_post_mean",
                "actual_minus_trend_prediction"
            ]:
                row[column] = None

        results.append(row)

# Save outputs
Path("reports").mkdir(exist_ok=True)

results_df = pd.DataFrame(results)
benchmark_df = pd.DataFrame(benchmark_results)

results_df.to_csv("reports/event_study_v3.csv", index=False)
benchmark_df.to_csv("reports/dior_benchmark_v3.csv", index=False)

print("\nEVENT STUDY V3 — SEASONALITY AND PRE-TREND")
print(results_df.to_string(index=False))

print("\nEXPLORATORY DIOR BENCHMARK")
if len(benchmark_df):
    print(benchmark_df.to_string(index=False))
else:
    print("No complete benchmark comparisons available.")

print("\nFILES SAVED:")
print("reports/event_study_v3.csv")
print("reports/dior_benchmark_v3.csv")
