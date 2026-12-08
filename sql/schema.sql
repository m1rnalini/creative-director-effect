CREATE TABLE brands (
  brand_id BIGSERIAL PRIMARY KEY,
  brand_name TEXT NOT NULL UNIQUE,
  parent_group TEXT,
  financial_disclosure_notes TEXT
);

CREATE TABLE appointments (
  event_id TEXT PRIMARY KEY,
  brand_id BIGINT REFERENCES brands(brand_id),
  designer TEXT NOT NULL,
  role_title TEXT,
  event_type TEXT NOT NULL CHECK (event_type IN ('appointment','departure')),
  announcement_date DATE NOT NULL,
  effective_date DATE,
  first_runway_date DATE,
  source_url TEXT NOT NULL,
  verification_status TEXT NOT NULL,
  notes TEXT
);

CREATE TABLE financial_metrics (
  metric_id BIGSERIAL PRIMARY KEY,
  brand_id BIGINT REFERENCES brands(brand_id),
  period_start DATE NOT NULL,
  period_end DATE NOT NULL,
  fiscal_year TEXT,
  metric TEXT NOT NULL,
  value NUMERIC,
  currency TEXT,
  unit TEXT,
  reporting_level TEXT NOT NULL CHECK (reporting_level IN ('brand','segment','group','proxy')),
  growth_basis TEXT,
  source_url TEXT NOT NULL,
  notes TEXT
);

CREATE TABLE search_interest (
  observation_id BIGSERIAL PRIMARY KEY,
  brand_id BIGINT REFERENCES brands(brand_id),
  observation_date DATE NOT NULL,
  query TEXT NOT NULL,
  geo TEXT,
  category TEXT,
  search_type TEXT,
  trends_index NUMERIC CHECK (trends_index BETWEEN 0 AND 100),
  source_file TEXT,
  retrieved_at TIMESTAMP
);

CREATE TABLE media_coverage (
  article_id TEXT PRIMARY KEY,
  brand_id BIGINT REFERENCES brands(brand_id),
  event_id TEXT REFERENCES appointments(event_id),
  published_at TIMESTAMP NOT NULL,
  publisher TEXT,
  headline TEXT NOT NULL,
  url TEXT NOT NULL UNIQUE,
  language TEXT,
  sentiment_label TEXT,
  sentiment_score NUMERIC,
  sentiment_method TEXT,
  manual_review BOOLEAN DEFAULT FALSE
);

CREATE TABLE sources (
  source_id TEXT PRIMARY KEY,
  dataset TEXT NOT NULL,
  record_id TEXT NOT NULL,
  source_url TEXT NOT NULL,
  publisher TEXT,
  published_at DATE,
  retrieved_at DATE NOT NULL,
  source_type TEXT,
  verification_notes TEXT
);
