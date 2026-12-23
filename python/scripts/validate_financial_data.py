import pandas as pd

path = "data/templates/financial_performance.csv"
df = pd.read_csv(path)

required = [
    "company", "brand", "fiscal_year", "revenue",
    "revenue_currency", "operating_profit",
    "operating_profit_currency", "operating_margin",
    "reporting_scope", "source_url", "notes"
]

missing = [column for column in required if column not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

print("Financial dataset structure is ready.")
print(f"Rows currently collected: {len(df)}")
print("\nColumns:")
print(df.columns.tolist())
