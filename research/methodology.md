# Methodology and Research Safeguards

## 1. Research Design

The Creative Director Effect is an observational, quantitative research project examining whether publicly announced creative-leadership transitions coincide with changes in luxury-brand consumer attention and financial performance.

The project combines two distinct empirical components:

1. A monthly interrupted time-series analysis of Google Trends search-interest data.
2. A descriptive comparison of annual financial performance before and after selected leadership transitions.

These components operate at different frequencies and measure different outcomes. They are interpreted separately rather than treated as a single causal model.

## 2. Event Definitions and Dates

The event register distinguishes between:

- `announcement_date`: the date the appointment or departure was publicly announced.
- `effective_start_date`: the date the designer formally began the role, where disclosed.
- `first_runway_date`: the first runway presentation for the house.
- `first_commercial_date`: the first commercial availability of a collection, where reliably documented.

The primary attention event date is the official announcement date. This captures the point at which the leadership change became public knowledge.

Announcement, effective-start and runway dates are not interchangeable. Where an exact date is unavailable, the dataset records the available information and notes the uncertainty.

## 3. Consumer Attention Data

Google Trends data are collected for six luxury fashion brands:

- Bottega Veneta
- Burberry
- Chanel
- Dior
- Gucci
- Saint Laurent

The dataset contains 864 monthly observations, covering January 2015 to December 2026.

The exports use the following settings:

- Geography: Worldwide
- Category: All categories
- Search type: Web Search
- Frequency: Monthly

Google Trends indices are sampled, normalised measures of relative search interest. They are not absolute search volumes.

Separate brand exports are normalised independently. Consequently, raw index levels and regression coefficients should not be compared across brands as if they shared a common scale. The analysis focuses on changes within each brand's own series.

Dior is included as an attention-data benchmark; it is not currently included in the financial event comparison.

## 4. Interrupted Time-Series Specification

The attention analysis uses interrupted time-series regression to examine changes in the level and trend of monthly search interest around leadership announcements.

The analysis uses 12-month and 18-month pre-event and post-event windows. The announcement month is excluded to avoid treating a partially exposed monthly observation as a full pre-event or post-event month.

The model includes:

- An intercept.
- A time trend.
- A post-event indicator, estimating a change in level.
- A post-event time interaction, estimating a change in trend.
- Annual sine and cosine terms to account for recurring seasonality.

The level coefficient estimates the change in the search-interest index associated with the post-event period, conditional on the model.

The trend coefficient estimates the change in the monthly slope after the event. It is expressed in search-index points per month.

These coefficients are not percentage changes and do not establish that the creative director caused the observed change.

A window is treated as incomplete when the required number of pre-event or post-event observations is unavailable. Incomplete windows are not interpreted as completed estimates.

## 5. Standard Errors and Multiple Testing

The regression uses heteroskedasticity-and-autocorrelation-consistent (HAC) standard errors.

The primary reported specification uses a HAC maximum lag of three months. HAC lags of one and six months are retained as sensitivity checks.

The primary level and trend p-values are adjusted separately using the Benjamini-Hochberg procedure. The adjustment is applied across the available actual-event tests, including both analysis windows.

Placebo level and trend tests are adjusted separately across the available placebo tests.

The three-month primary lag is a reporting choice within an exploratory analysis, not a preregistered specification. Results should therefore be interpreted with the alternative-lag checks and the wider research limitations in mind.

## 6. Placebo Tests

Placebo tests apply the same general interrupted time-series approach to dates before the actual leadership announcement.

For the 12-month analysis, placebo dates are positioned 18 and 24 months before the actual event, where sufficient observations are available.

These tests assess whether similar statistical patterns appear at dates when the leadership announcement did not occur.

A result is classified as placebo-sensitive when at least one available placebo level or trend test is statistically significant after the relevant multiple-testing adjustment.

Placebo sensitivity weakens the case that the observed pattern is specific to the actual announcement. It does not, by itself, identify the alternative cause of the pattern.

Placebo tests are not available for every event because some events do not have sufficient historical observations.

## 7. Evidence Classification

The project classifies attention results using the primary HAC specification, adjusted p-values and placebo results.

The classifications distinguish between:

- A primary statistical signal.
- A primary signal that is also placebo-sensitive.
- No corrected primary statistical signal.
- Insufficient data.
- An unavailable placebo assessment.

A statistically significant coefficient is not automatically evidence of a causal effect. Placebo sensitivity, window consistency, sample coverage and sensitivity checks must be considered alongside statistical significance.

Sensitivity results at HAC lags one and six are diagnostic checks. They should not be described as independently confirmed results after multiple-testing correction unless the relevant adjusted tests have actually been performed.

## 8. Financial Performance Data

The financial dataset contains 42 annual observations drawn from public company reporting.

It includes:

- Kering brand-level data for Gucci, Saint Laurent and Bottega Veneta.
- Burberry Group plc company-level data.
- Chanel Limited consolidated company-level data.

Financial measures are retained with their original reporting definitions and currencies.

Kering's recurring operating income, Burberry's adjusted operating profit and Chanel's operating profit are distinct measures. They should not be treated as directly interchangeable.

The reporting scope also differs. Kering's figures are brand-level, while the Burberry and Chanel figures are company-level. Chanel's consolidated figures do not represent the performance of its fashion division alone.

The analysis therefore focuses on within-entity changes over time rather than direct comparisons of raw financial amounts across companies.

Revenue, operating profit and operating margin are examined separately. Currency, reporting scope, fiscal-year coverage and profit definitions are retained in the dataset.

Burberry's fiscal years end in March, so its annual figures do not align exactly with calendar-year event dates. This timing difference is considered when assigning pre-event and post-event financial years.

The first full financial year after a transition is used for the descriptive post-event comparison. The transition year is excluded from the two-year endpoint comparison where the methodology requires a full post-event year.

Financial comparisons are descriptive. They do not isolate the contribution of a creative director from pricing, product mix, marketing, macroeconomic conditions, management decisions or other influences.

## 9. Data Quality and Reproducibility

The validation script checks key source-data requirements, including:

- Required columns and non-missing fields.
- Event identifier uniqueness.
- Duplicate financial records.
- Google Trends observation coverage.
- Google Trends index values within the expected 0–100 range.

The analysis scripts generate derived reports and figures from the source datasets.

The principal analytical outputs include regression results, placebo results, evidence classifications, financial summaries, financial event comparisons, a master research dataset and regression coefficient visualisations.

Source files, analytical scripts and derived outputs should remain distinguishable. Derived outputs should be reproducible from the documented source data and scripts.

## 10. Limitations and Potential Bias

The project has several important limitations:

- Google Trends provides relative search-interest indices rather than absolute search volumes.
- Separate brand exports cannot be compared on a shared absolute scale.
- Monthly data cannot identify precise daily reactions to announcements.
- Search interest does not necessarily translate into purchases, revenue or brand equity.
- Annual financial data provide limited temporal precision.
- Financial reporting scopes and profit definitions differ across companies.
- Private-company disclosures may be incomplete or unavailable.
- Leadership changes may be responses to existing business performance or strategic difficulties.
- Concurrent campaigns, collections, market conditions and management changes may influence the outcomes.
- The sample of leadership transitions is small.
- Placebo tests and statistical corrections reduce some risks but do not establish causal identification.

The 2020 pandemic period and changes in accounting standards may also affect financial comparability and should be considered when interpreting historical trends.

## 11. Interpretation and Research Principle

The project investigates whether creative-leadership transitions coincide with measurable changes in consumer attention and financial performance.

It does not claim that a creative director independently caused a change in search interest, revenue or operating profit.

Statistical significance is not equivalent to commercial importance, and descriptive financial changes are not proof of designer-specific impact.

The objective is to produce transparent, reproducible research that distinguishes observed patterns from plausible explanations and clearly identifies where the available evidence is insufficient to support stronger conclusions.
