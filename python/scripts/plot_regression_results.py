import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv("reports/event_study_v41_regression.csv")

# Keep only the primary HAC specification.
df = df[df["hac_lag"] == 3].copy()
df = df[df["status"] == "Complete"].copy()

df["label"] = (
    df["brand"] + " — " + df["designer"]
    + " (" + df["window"].astype(str) + "m)"
)

# Preserve a consistent order.
order = [
    "Gucci — Demna (12m)",
    "Gucci — Demna (18m)",
    "Saint Laurent — Anthony Vaccarello (12m)",
    "Saint Laurent — Anthony Vaccarello (18m)",
    "Burberry — Daniel Lee (12m)",
    "Burberry — Daniel Lee (18m)",
    "Bottega Veneta — Louise Trotter (12m)",
    "Bottega Veneta — Louise Trotter (18m)",
    "Chanel — Matthieu Blazy (12m)",
    "Chanel — Matthieu Blazy (18m)",
]

df["label"] = pd.Categorical(
    df["label"], categories=order, ordered=True
)
df = df.sort_values("label")

fig, axes = plt.subplots(
    1, 2, figsize=(16, 9), sharey=True
)

metrics = [
    ("level_change", "level_p_BH", "Estimated immediate level change"),
    ("trend_change", "trend_p_BH", "Estimated monthly trend change"),
]

y = range(len(df))

for ax, (estimate, pvalue, heading) in zip(axes, metrics):
    significant = df[pvalue] < 0.05

    for window, marker in [(12, "o"), (18, "s")]:
        subset = df[df["window"] == window]
        positions = [
            list(df.index).index(i) for i in subset.index
        ]

        sig = subset[pvalue] < 0.05

        ax.scatter(
            subset[estimate],
            positions,
            marker=marker,
            s=85,
            facecolors="C0" if window == 12 else "C1",
            edgecolors="black",
            linewidths=0.8,
            label=f"{window}-month window",
            zorder=3
        )

        # Overlay hollow markers for non-significant estimates.
        nonsig = subset[~sig]
        nonsig_positions = [
            list(df.index).index(i) for i in nonsig.index
        ]

        ax.scatter(
            nonsig[estimate],
            nonsig_positions,
            marker=marker,
            s=85,
            facecolors="none",
            edgecolors="black",
            linewidths=1.2,
            zorder=4
        )

    ax.axvline(0, linestyle="--", linewidth=1)
    ax.set_title(heading)
    ax.set_xlabel("Coefficient estimate")
    ax.grid(axis="x", alpha=0.25)
    ax.legend()

axes[0].set_yticks(list(y))
axes[0].set_yticklabels(df["label"])
axes[0].invert_yaxis()

fig.suptitle(
    "Creative Director Appointments: Interrupted Time-Series Results",
    fontsize=15
)

fig.text(
    0.5, 0.015,
    "Primary specification: HAC lag 3. "
    "Filled markers: BH-adjusted p < 0.05. "
    "Hollow markers: not significant. "
    "Coefficients are not percentage changes. "
    "Placebo sensitivity is assessed separately.",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.05, 1, 0.95])

Path("reports").mkdir(exist_ok=True)
output = "reports/event_study_v41_coefficients.png"
plt.savefig(output, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", output)
