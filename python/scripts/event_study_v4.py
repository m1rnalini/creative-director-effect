import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path

DATA_FILE = "data/templates/search_interest.csv"
EVENT_FILE = "data/templates/appointments.csv"

WINDOWS = [12, 18]
PLACEBO_OFFSETS = [18, 24]
HAC_LAGS = 3

data = pd.read_csv(DATA_FILE)
events = pd.read_csv(EVENT_FILE)

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(
    events["announcement_date"]
)

data["month"] = data["date"].dt.to_period("M")
events["event_month"] = events["announcement_date"].dt.to_period("M")

def fit_interrupted_series(brand, event_month, window):
    """Fit an interrupted time-series model around one event."""

    subset = data[data["brand"] == brand].copy()

    subset["event_time"] = (
        subset["month"].apply(lambda x: x.ordinal)
        - event_month.ordinal
    )

    # Exclude the announcement month because it may contain
    # both pre-announcement and post-announcement observations.
    subset = subset[
        subset["event_time"].between(-window, window)
        & (subset["event_time"] != 0)
    ].copy()

    pre_count = (subset["event_time"] < 0).sum()
    post_count = (subset["event_time"] > 0).sum()

    if pre_count != window or post_count != window:
        return {
            "status": "Insufficient observations",
            "pre_observations": int(pre_count),
            "post_observations": int(post_count)
        }

    t = subset["event_time"].to_numpy(dtype=float)
    y = subset["trends_index"].to_numpy(dtype=float)

    post = (t > 0).astype(float)
    post_trend = np.where(t > 0, t, 0.0)

    # Annual seasonality represented by sine and cosine terms.
    month_number = subset["date"].dt.month.to_numpy()
    seasonal_sin = np.sin(2 * np.pi * month_number / 12)
    seasonal_cos = np.cos(2 * np.pi * month_number / 12)

    X = pd.DataFrame({
        "intercept": 1.0,
        "time_trend": t,
        "post_level_change": post,
        "post_trend_change": post_trend,
        "annual_sin": seasonal_sin,
        "annual_cos": seasonal_cos
    })

    model = sm.OLS(y, X).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": HAC_LAGS}
    )

    level_ci = model.conf_int().loc["post_level_change"]
    trend_ci = model.conf_int().loc["post_trend_change"]

    return {
        "status": "Complete",
        "pre_observations": int(pre_count),
        "post_observations": int(post_count),
        "level_change": model.params["post_level_change"],
        "level_p_value": model.pvalues["post_level_change"],
        "level_ci_lower": level_ci.iloc[0],
        "level_ci_upper": level_ci.iloc[1],
        "trend_change_per_month": model.params["post_trend_change"],
        "trend_p_value": model.pvalues["post_trend_change"],
        "trend_ci_lower": trend_ci.iloc[0],
        "trend_ci_upper": trend_ci.iloc[1],
        "r_squared": model.rsquared
    }


results = []
placebo_results = []

# Actual appointment and departure events
for _, event in events.iterrows():
    for window in WINDOWS:
        result = fit_interrupted_series(
            event["brand"],
            event["event_month"],
            window
        )

        results.append({
            "event_id": event["event_id"],
            "brand": event["brand"],
            "designer": event["designer"],
            "event_type": event["event_type"],
            "event_date": event["announcement_date"].date(),
            "window_months": window,
            **result
        })

# Placebo tests: appointments only.
# Each fake date is 18 or 24 months before the real announcement.
# The 12-month window must finish before the actual announcement.
for _, event in events[events["event_type"] == "appointment"].iterrows():
    actual_month = event["event_month"]

    for offset in PLACEBO_OFFSETS:
        fake_month = actual_month - offset
        window = 12

        result = fit_interrupted_series(
            event["brand"],
            fake_month,
            window
        )

        placebo_results.append({
            "event_id": event["event_id"],
            "brand": event["brand"],
            "actual_announcement": event["announcement_date"].date(),
            "placebo_month": str(fake_month),
            "months_before_actual": offset,
            "window_months": window,
            **result
        })

Path("reports").mkdir(exist_ok=True)

results_df = pd.DataFrame(results)
placebo_df = pd.DataFrame(placebo_results)

results_df.to_csv(
    "reports/event_study_v4_regression.csv",
    index=False
)

placebo_df.to_csv(
    "reports/event_study_v4_placebos.csv",
    index=False
)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 220)

print("\nINTERRUPTED TIME-SERIES REGRESSION")
print(results_df.round(4).to_string(index=False))

print("\nPLACEBO TESTS")
print(placebo_df.round(4).to_string(index=False))

print("\nFILES SAVED:")
print("reports/event_study_v4_regression.csv")
print("reports/event_study_v4_placebos.csv")
