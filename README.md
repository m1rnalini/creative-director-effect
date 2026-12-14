# The Creative Director Effect
A reproducible, source-led portfolio project exploring relationships between creative leadership changes, consumer attention, media reception and luxury-brand financial performance.

> **Research integrity:** this project is observational. It does not claim that a designer appointment causes revenue changes. Brand-level financial data, parent-group proxies and unavailable observations must remain clearly distinguished.

## Quick start
1. Create a Python 3.11 environment and install `requirements.txt`.
2. Copy `.env.example` to `.env` and set your PostgreSQL URL (optional for the CSV-only MVP).
3. Run `python -m pip install -r requirements.txt`.
4. Run `python python/scripts/validate_data.py`.
5. Run `python python/scripts/analyse_attention.py`.
6. Run the R script in `r/` after installing the listed R packages.

## Project status
- [x] Initial research protocol and data dictionary
- [x] Seeded, source-linked creative leadership event register
- [x] CSV templates for financials, Google Trends and media observations
- [x] Python validation and exploratory analysis scripts
- [x] PostgreSQL schema
- [x] R event-window and regression starter
- [x] TypeScript dashboard starter
- [ ] Download and archive annual reports and official financial tables
- [ ] Collect Google Trends exports using documented query settings
- [ ] Build and validate media corpus
- [ ] Complete event-study and robustness checks
- [ ] Deploy dashboard

## Repository layout
- `data/raw/`: untouched source exports (never overwrite)
- `data/processed/`: reproducible derived data
- `data/templates/`: CSV headers and starter event register
- `research/`: hypotheses, methods, definitions and limitations
- `python/`: ingestion, validation and analysis
- `r/`: statistical analysis
- `sql/`: database schema
- `frontend/`: TypeScript + React dashboard starter
- `reports/`: generated tables and figures

## Data collection rules
1. Record a source URL and retrieval date for every manually collected observation.
2. Preserve original units, fiscal period, currency and reporting basis.
3. Do not compare parent-group revenue with brand revenue as if equivalent.
4. Google Trends values are normalised 0–100 indices, not absolute search volumes.
5. Appointment announcement, start date, first runway presentation and first commercial delivery are different events. Keep them separate.
6. Never infer missing values as zero.
7. Keep a raw copy of every downloaded file and record its checksum in your research log.

## Run
```bash
python -m pip install -r requirements.txt
python python/scripts/validate_data.py
python python/scripts/analyse_attention.py
```

See `research/methodology.md` before interpreting any output.
