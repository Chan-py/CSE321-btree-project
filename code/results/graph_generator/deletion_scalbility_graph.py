import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =========================
# Config
# =========================
INPUT_CSV = "../deletion_summary.csv"
OUTPUT_DIR = Path("../figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

orders = [6, 10, 20]
tree_order = ["btree", "bstar", "bplus"]
fractions = [0.1, 0.2, 0.4, 0.6]

tree_labels = {
    "btree": "B-tree",
    "bstar": "B*-tree",
    "bplus": "B+-tree",
}

colors = {
    "btree": "#4C72B0",
    "bstar": "#55A868",
    "bplus": "#C44E52",
}

markers = {
    "btree": "o",
    "bstar": "s",
    "bplus": "^",
}

# =========================
# Load data
# =========================
df = pd.read_csv(INPUT_CSV)
df["tree"] = df["tree"].str.lower()
df["order_d"] = df["order_d"].astype(int)

# =========================
# Plot
# =========================
fig, ax = plt.subplots(figsize=(7.2, 4.6))

for tree in tree_order:
    means = []
    for frac in fractions:
        rows = df[(df["tree"] == tree) & (df["fraction"] == frac)]
        if rows.empty:
            raise ValueError(f"Missing data for tree={tree}, frac={frac}")
        # average across the three orders (d = 6, 10, 20)
        mean_time = rows["total_time_sec"].mean()
        means.append(mean_time)

    ax.plot(
        fractions,
        means,
        label=tree_labels[tree],
        color=colors[tree],
        marker=markers[tree],
        markersize=8,
        linewidth=2,
        markeredgecolor="black",
        markeredgewidth=0.6,
    )

# Axis — linear scale on both axes so the linear trend is visually apparent
ax.set_xlabel("Deletion Fraction", fontsize=12)
ax.set_ylabel("Deletion Time (sec, mean over $d$)", fontsize=12)

ax.set_xticks(fractions)
ax.set_xticklabels([str(f) for f in fractions], fontsize=11)

# Style
ax.grid(True, linestyle="--", linewidth=0.6, alpha=0.55)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Start y-axis at 0 to make the linear scaling visually obvious
ax.set_ylim(bottom=0)

ax.legend(
    frameon=False,
    fontsize=11,
    ncol=3,
    loc="upper left",
)

plt.tight_layout()

fig.savefig(OUTPUT_DIR / "deletion_scalability.png", dpi=300)
fig.savefig(OUTPUT_DIR / "deletion_scalability.pdf")
plt.close(fig)

print("Deletion scalability plot generated.")