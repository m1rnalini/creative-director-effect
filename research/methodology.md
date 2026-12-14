# Methodology and research safeguards

## Design
An observational, mixed-frequency panel with event windows around publicly announced creative-leadership changes. The unit of analysis varies by dataset: daily/monthly brand attention, article-level media observations, and annual/quarterly financial disclosures.

## Event definitions
- `announcement_date`: date the house or parent officially announced the appointment/departure.
- `effective_start_date`: date the designer formally began the role, if disclosed.
- `first_runway_date`: date of first runway presentation for the house.
- `first_commercial_date`: first commercial availability, only when reliably documented.

Do not collapse these into one date. The event register includes only fields supported by sources; blank means not yet verified.

## Event windows
Primary descriptive windows: [-30,-1], [0,7], [8,30], [31,90] days relative to announcement. For monthly Trends data, use monthly bins and acknowledge coarse temporal resolution. Avoid treating daily search data as independent observations.

## Financial measures
Prioritise brand-level reported revenue and comparable growth measures. If only parent-group or segment-level data is available, label it as a proxy and do not pool it with brand-level values without explicit modelling and sensitivity analysis. Record fiscal year-end, currency, accounting basis and whether figures are reported or constant-currency.

## Attention
Google Trends is sampled and normalised to the selected query set/time range. Values are relative indices, not search counts. Export each brand consistently with the same geography, category, search type and date range. Save the exact query configuration.

## Media
Store article URL, publisher, publication timestamp, headline, brand, event link, and sentiment method. Deduplicate syndicated copies. Automated sentiment is a noisy proxy for editorial tone and must be manually checked on a stratified sample.

## Statistical approach
Start with plots and descriptive event windows. For panel analysis, consider brand and time fixed effects and controls for broader luxury-market conditions. Annual financial data cannot support precise daily event studies. Do not make causal claims from before/after comparisons.

## Missingness and bias
- Private houses may not disclose standalone financials.
- Parent-company reporting may aggregate multiple brands.
- Search indices depend on query construction and Google sampling.
- Media databases have geographic, language and publisher coverage biases.
- Creative leadership changes are often endogenous to brand performance and strategy.

## Ethics and interpretation
The Creative Director Impact Score is a transparent exploratory composite, not an established valuation metric or causal measure. It must show its components and missing-data coverage. Never rank a brand when the underlying data are not comparable.
