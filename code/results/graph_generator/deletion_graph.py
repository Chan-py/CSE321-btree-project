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

hatches = {
    "btree": "",
    "bstar": "//",
    "bplus": "\\\\",
}

# =========================
# Load data
# =========================
df = pd.read_csv(INPUT_CSV)
df["tree"] = df["tree"].str.lower()
df["order_d"] = df["order_d"].astype(int)

# =========================
# Plot function
# =========================
def plot_fraction(frac):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))

    bar_width = 0.22
    group_gap = 0.55

    x_base = np.arange(len(orders)) * (len(tree_order) * bar_width + group_gap)

    df_f = df[df["fraction"] == frac]

    for i, tree in enumerate(tree_order):
        values = []
        for d in orders:
            row = df_f[(df_f["tree"] == tree) & (df_f["order_d"] == d)]
            if row.empty:
                raise ValueError(f"Missing data for tree={tree}, order={d}, frac={frac}")
            values.append(row.iloc[0]["total_time_sec"])

        x = x_base + i * bar_width

        ax.bar(
            x,
            values,
            width=bar_width,
            label=tree_labels[tree],
            color=colors[tree],
            edgecolor="black",
            linewidth=0.7,
            hatch=hatches[tree],
            alpha=0.92,
        )

    # Axis
    ax.set_xticks(x_base + bar_width)
    ax.set_xticklabels([f"d = {d}" for d in orders], fontsize=11)

    ax.set_ylabel("Deletion Time (sec)", fontsize=12)
    ax.set_xlabel("Tree Order", fontsize=12)

    # Style
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.55)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Legend inside the plot area, top — no title to clash with
    ax.legend(
        frameon=False,
        fontsize=10,
        ncol=3,
        loc="upper center",
    )

    # Add headroom so the legend doesn't overlap the tallest bar
    ymax = ax.get_ylim()[1]
    ax.set_ylim(top=ymax * 1.18)

    plt.tight_layout()

    fig.savefig(OUTPUT_DIR / f"deletion_frac_{int(frac*10)}.png", dpi=300)
    fig.savefig(OUTPUT_DIR / f"deletion_frac_{int(frac*10)}.pdf")
    plt.close(fig)


# =========================
# Generate all 4 plots
# =========================
for frac in fractions:
    plot_fraction(frac)

print("Deletion plots generated.")