import numpy as np
import pandas as pd
import statsmodels.api as sm
from pathlib import Path
from statsmodels.stats.multitest import multipletests

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

data = pd.read_csv("data/templates/search_interest.csv")
events = pd.read_csv("data/templates/appointments.csv")

data["date"] = pd.to_datetime(data["date"])
events["announcement_date"] = pd.to_datetime(events["announcement_date"])

data["month"] = data["date"].dt.to_period("M")
events["event_month"] = events["announcement_date"].dt.to_period("M")

WINDOWS = [12, 18]
HAC_LAGS = [1, 3, 6]
PRIMARY_LAG = 3
PLACEBO_OFFSETS = [18, 24]


# --------------------------------------------------
# INTERRUPTED TIME-SERIES MODEL
# --------------------------------------------------

def run_model(brand, event_month, window, lag):
    subset = data[data["brand"] == brand].copy()

    subset["t"] = (
        subset["month"].apply(lambda x: x.ordinal)
        - event_month.ordinal
    )

    # Exclude the announcement month.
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
        subset["trends_index"].to_numpy(dtype=float),
        X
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


# --------------------------------------------------
# RUN ACTUAL EVENT MODELS
# --------------------------------------------------

actual_rows = []

for _, event in events.iterrows():
    for window in WINDOWS:
        for lag in HAC_LAGS:
            result = run_model(
                event["brand"],
                event["event_month"],
                window,
                lag
            )

            row = {
                "event_id": event["event_id"],
                "brand": event["brand"],
                "designer": event["designer"],
                "event_type": event["event_type"],
                "window": window,
                "hac_lag": lag,
                "status": (
                    "Complete"
                    if result is not None
                    else "Insufficient observations"
                )
            }

            if result is not None:
                row.update(result)

            actual_rows.append(row)


# --------------------------------------------------
# RUN PLACEBO MODELS
# Placebos are 12-month windows, as in the original.
# --------------------------------------------------

# --------------------------------------------------
# RUN WINDOW-MATCHED PLACEBO MODELS
# Each actual window gets placebo windows of the same length.
# --------------------------------------------------

placebo_rows = []

for _, event in events[
    events["event_type"] == "appointment"
].iterrows():

    for window in WINDOWS:

        # Placebo dates are sufficiently before the real event.
        placebo_offsets = [window + 6, window + 12]

        for offset in placebo_offsets:
            fake_month = event["event_month"] - offset

            for lag in HAC_LAGS:
                result = run_model(
                    event["brand"],
                    fake_month,
                    window,
                    lag
                )

                row = {
                    "event_id": event["event_id"],
                    "brand": event["brand"],
                    "window": window,
                    "placebo_month": str(fake_month),
                    "months_before_actual": offset,
                    "hac_lag": lag,
                    "status": (
                        "Complete"
                        if result is not None
                        else "Insufficient observations"
                    )
                }

                if result is not None:
                    row.update(result)

                placebo_rows.append(row)
actual = pd.DataFrame(actual_rows)
placebos = pd.DataFrame(placebo_rows)


# --------------------------------------------------
# MULTIPLE-TESTING CORRECTION
# Primary actual-event tests: HAC lag 3 only.
# Correct level and trend tests separately.
# --------------------------------------------------

actual["level_p_BH"] = np.nan
actual["trend_p_BH"] = np.nan

primary_mask = (
    (actual["hac_lag"] == PRIMARY_LAG)
    & (actual["status"] == "Complete")
)

for column in ["level_p", "trend_p"]:
    valid = primary_mask & actual[column].notna()

    if valid.sum() > 0:
        actual.loc[valid, column + "_BH"] = multipletests(
            actual.loc[valid, column],
            method="fdr_bh"
        )[1]


# --------------------------------------------------
# PLACEBO CORRECTION
# Correct placebo tests separately, using HAC lag 3.
# --------------------------------------------------

placebos["level_p_BH"] = np.nan
placebos["trend_p_BH"] = np.nan

placebo_primary_mask = (
    (placebos["hac_lag"] == PRIMARY_LAG)
    & (placebos["status"] == "Complete")
)

for column in ["level_p", "trend_p"]:
    valid = placebo_primary_mask & placebos[column].notna()

    if valid.sum() > 0:
        placebos.loc[valid, column + "_BH"] = multipletests(
            placebos.loc[valid, column],
            method="fdr_bh"
        )[1]


# --------------------------------------------------
# SUMMARISE EVIDENCE
# Primary classification uses HAC lag 3 and BH values.
# Lags 1 and 6 are sensitivity checks.
# --------------------------------------------------

summary = []

for (event_id, brand, designer, event_type, window), group in actual.groupby(
    ["event_id", "brand", "designer", "event_type", "window"]
):

    primary = group[
        (group["hac_lag"] == PRIMARY_LAG)
        & (group["status"] == "Complete")
    ]

    if primary.empty:
        level_sig = False
        trend_sig = False
        classification = "Insufficient data"
        primary_level_p = np.nan
        primary_trend_p = np.nan
        primary_level_bh = np.nan
        primary_trend_bh = np.nan

    else:
        primary_row = primary.iloc[0]

        primary_level_p = primary_row["level_p"]
        primary_trend_p = primary_row["trend_p"]
        primary_level_bh = primary_row["level_p_BH"]
        primary_trend_bh = primary_row["trend_p_BH"]

        level_sig = (
            pd.notna(primary_level_bh)
            and primary_level_bh < 0.05
        )

        trend_sig = (
            pd.notna(primary_trend_bh)
            and primary_trend_bh < 0.05
        )

        if level_sig or trend_sig:
            classification = "Primary statistical signal"
        else:
            classification = "No corrected primary signal"

    # Sensitivity checks: unadjusted p-values at lags 1 and 6.
    sensitivity = group[
        (group["hac_lag"].isin([1, 6]))
        & (group["status"] == "Complete")
    ]

    level_sensitivity = (
        (sensitivity["level_p"] < 0.05).any()
        if not sensitivity.empty else False
    )

    trend_sensitivity = (
        (sensitivity["trend_p"] < 0.05).any()
        if not sensitivity.empty else False
    )

  
    # Compare placebo tests for the same event AND the same window.
    placebo_group = placebos[
        (placebos["event_id"] == event_id)
        & (placebos["window"] == window)
        & (placebos["hac_lag"] == PRIMARY_LAG)
        & (placebos["status"] == "Complete")
    ]



    placebo_trend_flag = (
        (placebo_group["trend_p_BH"] < 0.05).any()
        if not placebo_group.empty else False
    )

    placebo_level_flag = (
        (placebo_group["level_p_BH"] < 0.05).any()
        if not placebo_group.empty else False
    )

    if classification == "Primary statistical signal":
        if placebo_trend_flag or placebo_level_flag:
            classification = "Primary signal; placebo-sensitive"
        elif not placebo_group.empty:
            classification = "Primary signal; no significant placebo detected"
        else:
            classification = "Primary signal; placebo assessment unavailable"

    summary.append({
        "event_id": event_id,
        "brand": brand,
        "designer": designer,
        "event_type": event_type,
        "window_months": window,
        "primary_hac_lag": PRIMARY_LAG,
        "primary_level_p": primary_level_p,
        "primary_level_p_BH": primary_level_bh,
        "primary_trend_p": primary_trend_p,
        "primary_trend_p_BH": primary_trend_bh,
        "primary_level_signal": level_sig,
        "primary_trend_signal": trend_sig,
        "level_significant_in_sensitivity": level_sensitivity,
        "trend_significant_in_sensitivity": trend_sensitivity,
        "significant_placebo_level": placebo_level_flag,
        "significant_placebo_trend": placebo_trend_flag,
        "evidence_classification": classification
    })


summary = pd.DataFrame(summary)


# --------------------------------------------------
# SAVE OUTPUTS
# --------------------------------------------------

Path("reports").mkdir(exist_ok=True)

actual.to_csv(
    "reports/event_study_v41_regression.csv",
    index=False
)

placebos.to_csv(
    "reports/event_study_v41_placebos.csv",
    index=False
)

summary.to_csv(
    "reports/event_study_v41_summary.csv",
    index=False
)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 240)

print("\nPRIMARY ACTUAL-EVENT RESULTS (HAC LAG 3)")
print(
    actual[actual["hac_lag"] == PRIMARY_LAG]
    .round(4)
    .to_string(index=False)
)

print("\nPLACEBO RESULTS (HAC LAG 3)")
print(
    placebos[placebos["hac_lag"] == PRIMARY_LAG]
    .round(4)
    .to_string(index=False)
)

print("\nFINAL EVIDENCE CLASSIFICATION")
print(summary.to_string(index=False))

print("\nFILES SAVED:")
print("reports/event_study_v41_regression.csv")
print("reports/event_study_v41_placebos.csv")
print("reports/event_study_v41_summary.csv")
