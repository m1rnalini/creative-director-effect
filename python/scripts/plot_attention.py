import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

source = Path("data/templates/search_interest.csv")
output = Path("reports/brand_attention.png")

df = pd.read_csv(source)
df["date"] = pd.to_datetime(df["date"])

plt.figure(figsize=(14, 7))

for brand, group in df.groupby("brand"):
    group = group.sort_values("date")
    plt.plot(
        group["date"],
        group["trends_index"],
        label=brand
    )

plt.title("Luxury Fashion Brand Search Interest (2015–2026)")
plt.xlabel("Date")
plt.ylabel("Google Trends Index (0–100)")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()

output.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(output, dpi=200)
print(f"Graph saved to {output}")
