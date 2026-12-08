from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data/templates/search_interest.csv"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)

def main():
    df = pd.read_csv(INPUT)
    if df.empty or df["trends_index"].dropna().empty:
        print("No Google Trends observations yet. Add rows to data/templates/search_interest.csv.")
        return
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["trends_index"] = pd.to_numeric(df["trends_index"], errors="coerce")
    df = df.dropna(subset=["date", "trends_index"])
    summary = (df.groupby("brand")["trends_index"]
                 .agg(["count", "mean", "std", "min", "max"])
                 .reset_index())
    summary.to_csv(OUT / "attention_summary.csv", index=False)
    for brand, group in df.groupby("brand"):
        group = group.sort_values("date")
        plt.figure(figsize=(10, 4))
        plt.plot(group["date"], group["trends_index"])
        plt.title(f"Google Trends interest — {brand}")
        plt.ylabel("Normalised index (0–100)")
        plt.xlabel("Date")
        plt.tight_layout()
        safe = "".join(c.lower() if c.isalnum() else "_" for c in brand)
        plt.savefig(OUT / f"trends_{safe}.png", dpi=160)
        plt.close()
    print(summary.to_string(index=False))
    print(f"Saved outputs to {OUT}")

if __name__ == "__main__":
    main()
