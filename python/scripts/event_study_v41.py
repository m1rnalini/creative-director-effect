import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path
from statsmodels.stats.multitest import multipletests

data = pd.read_csv("data/templates/search_interest.csv")
events = pd.read_csv("data/templates/appointments.csv")

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])
data["month"] = data["date"].dt.to_period("M")
events["event_month"] = events["announcement_date"].dt.to_period("M")

WINDOWS = [12, 18]
HAC_LAGS = [1, 3, 6]
PLACEBO_OFFSETS = [18, 24]


def run_model(brand, event_month, window, lag):
    subset = data[data["brand"] == brand].copy()

    subset["t"] = (
        subset["month"].apply(lambda x: x.ordinal)
        - event_month.ordinal
    )

    subset = subset[
        subset["t"].between(-window, window)
        & (subset["t"] != 0)
    ].copy()

    pre_n = (subset["t"] < 0).sum()
    post_n = (subset["t"] > 0).sum()

    if pre_n != window or post_n != window:
        return None

    t = subset["t"].to_numpy(dtype=float)
    post = (t > 0).astype(float)
    post_trend = np.where(t > 0, t, 0)

    month_num = subset["date"].dt.month.to_numpy()
    sin = np.sin(2 * np.pi * month_num / 12)
    cos = np.cos(2 * np.pi * month_num / 12)

    X = pd.DataFrame({
        "intercept": 1.0,
        "time_trend": t,
        "post_level": post,
        "post_trend": post_trend,
        "annual_sin": sin,
        "annual_cos": cos
    })

    model = sm.OLS(
        subset["trends_index"].to_numpy(dtype=float), X
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": lag}
    )

    return {
        "level_change": model.params["post_level"],
        "level_p": model.pvalues["post_level"],
        "trend_change": model.params["post_trend"],
        "trend_p": model.pvalues["post_trend"],
        "r_squared": model.rsquared,
        "observations": len(subset)
    }


actual_rows = []
placebo_rows = []

# Actual event models, tested at three HAC lag settings.
for _, event in events.iterrows():
    for window in WINDOWS:
        for lag in HAC_LAGS:
            result = run_model(
                event["brand"], event["event_month"], window, lag
            )

            row = {
                "event_id": event["event_id"],
                "brand": event["brand"],
                "designer": event["designer"],
                "event_type": event["event_type"],
                "window": window,
                "hac_lag": lag,
                "status": "Complete" if result else "Insufficient observations"
            }

            if result:
                row.update(result)

            actual_rows.append(row)

# Placebo tests: 12-month models ending before the real announcement.
for _, event in events[events["event_type"] == "appointment"].iterrows():
    for offset in PLACEBO_OFFSETS:
        fake_month = event["event_month"] - offset

        for lag in HAC_LAGS:
            result = run_model(
                event["brand"], fake_month, 12, lag
            )

            row = {
                "event_id": event["event_id"],
                "brand": event["brand"],
                "placebo_month": str(fake_month),
                "months_before_actual": offset,
                "hac_lag": lag,
                "status": "Complete" if result else "Insufficient observations"
            }

            if result:
                row.update(result)

            placebo_rows.append(row)


actual = pd.DataFrame(actual_rows)
placebos = pd.DataFrame(placebo_rows)


def adjust_p_values(df, column):
    """Benjamini-Hochberg correction across available tests."""
    df[column + "_BH"] = np.nan
    valid = df[column].notna()

    if valid.sum():
        df.loc[valid, column + "_BH"] = multipletests(
            df.loc[valid, column],
            method="fdr_bh"
        )[1]

    return df


for column in ["level_p", "trend_p"]:
    actual = adjust_p_values(actual, column)
    placebos = adjust_p_values(placebos, column)


# Summarise evidence at each event/window across HAC specifications.
summary = []

for (event_id, brand, event_type, window), group in actual.groupby(
    ["event_id", "brand", "event_type", "window"]
):
    complete = group[group["status"] == "Complete"]

    if complete.empty:
        classification = "Insufficient data"
        level_significant = False
        trend_significant = False
    else:
        level_significant = (complete["level_p_BH"] < 0.05).any()
        trend_significant = (complete["trend_p_BH"] < 0.05).any()

        if level_significant or trend_significant:
            classification = "Statistical signal; interpret cautiously"
        else:
            classification = "No corrected statistical signal"

    placebo_group = placebos[
        (placebos["event_id"] == event_id)
    ]

    placebo_trend_flag = (
        (placebo_group["trend_p_BH"] < 0.05).any()
        if not placebo_group.empty else False
    )

    if classification == "Statistical signal; interpret cautiously" and placebo_trend_flag:
        classification = "Placebo-sensitive statistical signal"

    summary.append({
        "event_id": event_id,
        "brand": brand,
        "event_type": event_type,
        "window_months": window,
        "level_signal_any_HAC": level_significant,
        "trend_signal_any_HAC": trend_significant,
        "significant_placebo_trend": placebo_trend_flag,
        "evidence_classification": classification
    })

summary = pd.DataFrame(summary)

Path("reports").mkdir(exist_ok=True)

actual.to_csv("reports/event_study_v41_regression.csv", index=False)
placebos.to_csv("reports/event_study_v41_placebos.csv", index=False)
summary.to_csv("reports/event_study_v41_summary.csv", index=False)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 220)

print("\nACTUAL EVENT MODELS")
print(actual.round(4).to_string(index=False))

print("\nPLACEBO MODELS")
print(placebos.round(4).to_string(index=False))

print("\nEVENT EVIDENCE SUMMARY")
print(summary.to_string(index=False))

print("\nSAVED:")
print("reports/event_study_v41_regression.csv")
print("reports/event_study_v41_placebos.csv")
print("reports/event_study_v41_summary.csv")
