# Data dictionary

## appointments.csv
`event_id` unique key; `brand`; `designer`; `role_title`; `event_type` (appointment/departure); `announcement_date`; `effective_date`; `first_runway_date`; `source_url`; `source_type`; `verification_status`; `notes`.

## financial_metrics.csv
`brand`, `period_start`, `period_end`, `fiscal_year`, `metric`, `value`, `currency`, `unit`, `reporting_level` (brand/segment/group/proxy), `growth_basis` (reported/constant_currency/like_for_like), `source_url`, `notes`.

## search_interest.csv
`date`, `brand`, `query`, `geo`, `category`, `search_type`, `trends_index`, `source_file`, `retrieved_at`.

## media_coverage.csv
`article_id`, `published_at`, `brand`, `event_id`, `publisher`, `headline`, `url`, `language`, `sentiment_label`, `sentiment_score`, `sentiment_method`, `manual_review`.

## sources.csv
`source_id`, `dataset`, `record_id`, `source_url`, `publisher`, `published_at`, `retrieved_at`, `source_type`, `verification_notes`.
