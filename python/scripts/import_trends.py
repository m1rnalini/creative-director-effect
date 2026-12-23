from pathlib import Path
from datetime import datetime, timezone
from io import StringIO
import re
import pandas as pd

SOURCE_DIR = Path("data/raw/google_trends")
OUTPUT = Path("data/templates/search_interest.csv")

BRANDS = {
    "gucci": "Gucci",
    "saint_laurent": "Saint Laurent",
    "bottega_veneta": "Bottega Veneta",
    "burberry": "Burberry",
    "chanel": "Chanel",
    "dior": "Dior",
}

frames = []
retrieved_at = datetime.now(timezone.utc).isoformat()

for filename, brand in BRANDS.items():
    path = SOURCE_DIR / f"{filename}.csv"

    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    content = path.read_text(encoding="utf-8-sig")
    lines = content.splitlines()

    header_index = next(
        (i for i, line in enumerate(lines)
         if line.strip().startswith("Month,")),
        None
    )

    if header_index is not None:
        raw = pd.read_csv(StringIO("\n".join(lines[header_index:])))
        raw.columns = raw.columns.str.strip()
        value_columns = [c for c in raw.columns if c != "Month"]

        if len(value_columns) != 1:
            raise ValueError(f"Unexpected columns in {path}: {list(raw.columns)}")

        df = raw[["Month", value_columns[0]]].copy()
        df.columns = ["date", "trends_index"]
        query = value_columns[0].split(":")[0].strip()

    else:
        # Headerless export: retain only rows containing a date and value.
        records = []
        for line in lines:
            parts = line.strip().split(",")
            if len(parts) != 2:
                continue

            date_text = parts[0].strip().strip('"')
            value_text = parts[1].strip().strip('"')

            if re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", date_text):
                records.append((date_text, value_text))

        if not records:
            raise ValueError(f"No date/value observations found in {path}")

        df = pd.DataFrame(records, columns=["date", "trends_index"])
        query = brand

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["trends_index"] = pd.to_numeric(df["trends_index"], errors="coerce")
    df = df.dropna(subset=["date", "trends_index"])

    if not df["trends_index"].between(0, 100).all():
        raise ValueError(f"Index outside 0–100 in {path}")

    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    df["brand"] = brand
    df["query"] = query
    df["geo"] = "Worldwide"
    df["category"] = "All categories"
    df["search_type"] = "Web Search"
    df["source_file"] = path.name
    df["retrieved_at"] = retrieved_at

    frames.append(df)

combined = pd.concat(frames, ignore_index=True)

columns = [
    "date", "brand", "query", "geo", "category",
    "search_type", "trends_index", "source_file", "retrieved_at"
]

combined = combined[columns].sort_values(["brand", "date"])

if combined.duplicated(["brand", "date"]).any():
    raise ValueError("Duplicate brand/date observations found.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
combined.to_csv(OUTPUT, index=False)

print("\nIMPORT SUCCESSFUL")
print(f"Total observations: {len(combined)}")
print("\nObservations by brand:")
print(combined.groupby("brand").size().to_string())
print(f"\nSaved to: {OUTPUT}")
print("\nPreview:")
print(combined.head(10).to_string(index=False))
