# The Creative Director Effect

**An empirical research project investigating the relationship between creative leadership transitions, consumer attention and luxury-brand financial performance.**

The Creative Director Effect is a reproducible, source-led fashion-business research project examining whether changes in creative leadership coincide with measurable changes in consumer attention and financial performance.

The project combines Google Trends data, corporate financial disclosures, creative-director appointment records and statistical analysis.

> **Research integrity:** This is an observational study. Statistical associations do not establish that a creative director caused a change in consumer attention, revenue or profitability.

---

## 1. Research questions

The project investigates five questions:

1. Do creative-director appointments coincide with changes in online consumer attention towards luxury fashion brands?
2. Are changes in attention reflected in subsequent financial performance?
3. Do these patterns differ across luxury fashion houses?
4. Are apparent attention changes robust to alternative model specifications and placebo-event tests?
5. What can publicly available data tell us about the commercial significance of creative leadership?

### Research scope

The initial empirical sample covers:

- Gucci
- Saint Laurent
- Bottega Veneta
- Burberry
- Chanel
- Dior (consumer-attention benchmark)

The event register contains six leadership events, including five appointments and one departure.

---

## 2. Project status

### Completed

- [x] Research questions and hypotheses
- [x] Creative leadership event register
- [x] Source-linked appointment records
- [x] Google Trends collection and import
- [x] 864 monthly consumer-attention observations
- [x] Financial dataset containing 42 records
- [x] Financial year-on-year analysis
- [x] Financial event-alignment analysis
- [x] Two-year financial event comparisons
- [x] Interrupted time-series regression
- [x] HAC-robust standard errors
- [x] Benjamini-Hochberg multiple-testing correction
- [x] Placebo-event tests
- [x] Evidence classification
- [x] Master research dataset
- [x] Regression coefficient visualisation
- [x] Source-data validation

### Further development

- [ ] Build a documented media-reception corpus
- [ ] Develop the TypeScript research dashboard
- [ ] Expand the sample of brands and leadership transitions
- [ ] Add additional robustness and sensitivity analyses
- [ ] Develop a more comprehensive causal-identification strategy

---

## 3. Data

### 3.1 Consumer attention

Source: Google Trends.

The dataset contains 864 monthly observations:

- Six brands
- 144 observations per brand
- January 2015 to December 2026
- Worldwide
- Web Search
- All categories

Google Trends provides a normalised index from 0 to 100, not absolute search volumes.

**Important:** Separate brand exports are independently normalised. Absolute index values and regression coefficients should therefore not be interpreted as directly comparable levels of popularity across brands.

The analysis focuses on changes within each brand's own search-interest series.

### 3.2 Financial performance

The financial dataset contains 42 annual observations.

| Entity | Coverage | Currency | Reporting basis |
|---|---|---|---|
| Gucci | 2015–2025 | EUR | Kering brand segment |
| Saint Laurent | 2015–2025 | EUR | Kering brand segment |
| Bottega Veneta | 2015–2025 | EUR | Kering brand segment |
| Burberry | FY2021–FY2026 | GBP | Group-level |
| Chanel | 2023–2025 | USD | Consolidated company-level |

Financial measures include:

- Revenue
- Operating profit or recurring operating income
- Operating margin
- Year-on-year growth
- Two-year compound annual growth rates
- Margin changes

Financial reporting scopes and profit definitions differ. Raw revenue and profit levels are not compared across entities or currencies.

Kering's recurring operating income, Burberry's adjusted operating profit and Chanel's operating profit are retained as distinct measures.

### 3.3 Leadership events

The event register records:

- Brand
- Creative director
- Event type
- Announcement date
- Effective date, where available
- First runway date, where available
- Source URL
- Verification status

Announcement, appointment commencement, first runway presentation and first commercial delivery are distinct milestones.

The attention analysis uses the announcement date as its primary event date.

---

## 4. Methodology

### 4.1 Exploratory attention analysis

Monthly Google Trends data is cleaned and analysed to examine brand-level attention patterns.

Scripts:

- `python/scripts/import_trends.py`
- `python/scripts/analyse_attention.py`
- `python/scripts/plot_attention.py`

### 4.2 Interrupted time-series regression

The main attention analysis uses an interrupted time-series specification.

The model estimates:

- A pre-event time trend
- An immediate post-event level change
- A change in the post-event trend
- Annual seasonality terms

The announcement month is excluded from the estimation window.

The analysis uses 12-month and 18-month pre/post windows.

Heteroskedasticity and autocorrelation-consistent standard errors are estimated using the Newey-West/HAC approach.

The primary specification uses HAC lag 3, with lags 1 and 6 retained as sensitivity checks.

### 4.3 Multiple-testing correction

Benjamini-Hochberg adjustments are applied separately to:

- Primary level-change tests
- Primary trend-change tests
- Placebo level-change tests
- Placebo trend-change tests

Primary adjusted p-values are used for the principal significance classifications.

Sensitivity indicators based on alternative HAC lags are diagnostic checks and should not be interpreted as additional multiple-testing-adjusted confirmation.

### 4.4 Placebo tests

Placebo event dates are placed 18 and 24 months before the actual appointment.

These tests examine whether statistically significant changes also appear at dates that do not correspond to the actual leadership announcement.

A significant placebo result weakens the interpretation that the observed pattern is specifically associated with the appointment.

Placebo tests use 12-month windows.

### 4.5 Financial event comparisons

Financial performance is examined using a pre-event year and the first full post-event financial year.

The analysis calculates:

- Revenue growth
- Operating-profit growth
- Two-year CAGR
- Change in operating margin

Transition years are excluded from the main two-year comparison.

Annual financial comparisons are descriptive. They cannot isolate the contribution of a creative director from other business influences.

---

## 5. Preliminary findings

The following findings reflect the current dataset and model specifications.

| Brand | Consumer-attention findings | Financial comparison |
|---|---|---|
| Gucci | 12-month trend signal, but placebo-sensitive; no corrected 18-month signal | Full post-event financial year unavailable |
| Saint Laurent | 12-month level signal; adjusted trend result does not meet the 5% threshold; placebo assessment unavailable | Revenue CAGR +24.18%; operating-profit CAGR +49.56%; margin +7.79 percentage points |
| Burberry | No corrected primary signal in either window | Revenue CAGR +2.48%; operating-profit CAGR -10.60%; margin -4.40 percentage points |
| Bottega Veneta | Significant results in both windows, but placebo-sensitive | Revenue CAGR +1.84%; operating-profit CAGR -7.49%; margin -3.37 percentage points |
| Chanel | Significant level and trend results in both windows, but placebo-sensitive | Revenue CAGR -1.10%; operating-profit CAGR -14.24%; margin -8.07 percentage points |

CAGRs are calculated over two-year comparison periods. Financial results are not evidence of designer-specific causal effects.

### Interpretation

Three distinctions matter:

1. Statistical significance does not establish causation.
2. Placebo-sensitive results require particular caution.
3. Consumer attention and financial performance are different outcomes and need not move together.

Chanel and Bottega Veneta show strong statistical attention patterns, but their placebo results prevent a straightforward attribution to the creative-director appointment.

Saint Laurent shows a positive financial comparison around the appointment period, but the comparison is descriptive and includes other possible influences.

---

## 6. Main outputs

Generated outputs are saved in `reports/`.

### Consumer attention and regression

- `brand_attention.png`
- `event_study_charts.png`
- `event_study_v41_coefficients.png`
- `event_study_v41_regression.csv`
- `event_study_v41_placebos.csv`
- `event_study_v41_summary.csv`

### Financial analysis

- `financial_yoy_analysis.csv`
- `financial_summary.csv`
- `financial_event_timeline.csv`
- `financial_event_impact.csv`
- `financial_gucci.png`
- `financial_saint_laurent.png`
- `financial_bottega_veneta.png`
- `financial_burberry.png`
- `financial_chanel.png`

### Combined research dataset

- `master_research_dataset.csv`

The master dataset joins financial event comparisons and consumer-attention evidence using event IDs.

---

## 7. Reproducibility

### Requirements

- Python 3.11 or later
- Packages listed in `requirements.txt`

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Run the analysis

Validate source data:

```bash
python python/scripts/validate_data.py
```

Run financial analysis:

```bash
python python/scripts/financial_analysis.py
```

Run financial event comparisons:

```bash
python python/scripts/financial_event_impact.py
```

Run attention regression and placebo tests:

```bash
python python/scripts/event_study_v41.py
```

Build the combined research dataset:

```bash
python python/scripts/build_master_dataset.py
```

Generate the regression coefficient chart:

```bash
python python/scripts/plot_regression_results.py
```

Generated files are written to `reports/`.

---

## 8. Limitations

This project has several important limitations.

**Observational design:** Creative-director appointments are not randomly assigned. The analysis cannot establish causal effects.

**Google Trends normalisation:** Search-interest indices are relative measures, not absolute search volumes. Separate brand exports should not be compared as if they shared a common scale.

**Short event windows:** Some events have insufficient historical or post-event observations. Saint Laurent's 18-month appointment window and its placebo tests are incomplete. The 2026 departure also has insufficient post-event observations.

**Placebo sensitivity:** Some statistically significant results also appear around placebo dates.

**Multiple comparisons:** Multiple brands, windows and model terms increase the risk of false-positive findings. The project applies Benjamini-Hochberg corrections to the primary and placebo test families.

**Financial reporting differences:** Brand-level and company-level figures, currencies and profit definitions are not uniform.

**Confounding influences:** Marketing expenditure, product cycles, macroeconomic conditions, management changes, pricing, distribution and wider luxury-market conditions may influence both attention and financial performance.

**Timing differences:** An announcement, effective appointment, runway debut and commercial product launch may affect consumers at different times.

**Media reception:** A systematic media corpus has not yet been completed. Media sentiment and editorial reception are therefore not currently established outcomes of this analysis.

---

## 9. Repository structure

```text
creative-director-effect/
│
├── data/
│   ├── raw/
│   │   └── google_trends/
│   ├── processed/
│   └── templates/
│       ├── appointments.csv
│       ├── financial_performance.csv
│       └── search_interest.csv
│
├── research/
│   ├── methodology.md
│   ├── data_dictionary.md
│   └── research_protocol.md
│
├── python/
│   └── scripts/
│       ├── validate_data.py
│       ├── import_trends.py
│       ├── analyse_attention.py
│       ├── plot_attention.py
│       ├── event_study_v41.py
│       ├── financial_analysis.py
│       ├── financial_event_impact.py
│       ├── build_master_dataset.py
│       └── plot_regression_results.py
│
├── r/
├── sql/
├── frontend/
├── reports/
├── requirements.txt
└── README.md
```

---

## 10. Future research

Potential extensions include:

- Expanding the sample to additional luxury fashion houses.
- Comparing appointment announcements with runway debuts and first commercial collections.
- Building a systematic fashion-media sentiment dataset.
- Incorporating control variables for macroeconomic and industry-wide changes.
- Testing alternative event-study specifications.
- Developing an interactive dashboard for exploring brand-level results.
- Examining the relationship between creative leadership, brand positioning and corporate financial strategy.

---

## 11. Research principle

The objective is not to prove that a particular creative director makes a brand more or less profitable.

It is to investigate, with transparent data and reproducible methods, how creative leadership transitions coincide with consumer attention and corporate performance—and where the available evidence is insufficient to support stronger conclusions.
