import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =========================
# Config
# =========================
INPUT_CSV = "../search_summary.csv"
OUTPUT_DIR = Path("../figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

orders = [6, 10, 20]
tree_order = ["btree", "bstar", "bplus"]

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

metrics = [
    ("total_time_sec", "Total Search Time (sec)", "search_total_time"),
    ("mean_time_sec", "Mean Search Time (sec)", "search_mean_time"),
]

# =========================
# Load data
# =========================
df = pd.read_csv(INPUT_CSV)
df["tree"] = df["tree"].str.lower()
df["order_d"] = df["order_d"].astype(int)

# =========================
# Plot function
# =========================
def plot_grouped_bar(metric, ylabel, filename):
    fig, ax = plt.subplots(figsize=(7.2, 4.2))

    bar_width = 0.22
    group_gap = 0.55

    x_base = np.arange(len(orders)) * (len(tree_order) * bar_width + group_gap)

    for i, tree in enumerate(tree_order):
        values = []
        for d in orders:
            row = df[(df["tree"] == tree) & (df["order_d"] == d)]
            values.append(row.iloc[0][metric])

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

    ax.set_xticks(x_base + bar_width)
    ax.set_xticklabels([f"d = {d}" for d in orders], fontsize=11)

    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_xlabel("Tree Order", fontsize=12)

    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.55)
    ax.set_axisbelow(True)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.legend(
        frameon=False,
        fontsize=10,
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.13),
    )

    plt.tight_layout()

    fig.savefig(OUTPUT_DIR / f"{filename}.png", dpi=300)
    fig.savefig(OUTPUT_DIR / f"{filename}.pdf")
    plt.close(fig)


# =========================
# Generate plots
# =========================
for metric, ylabel, filename in metrics:
    plot_grouped_bar(metric, ylabel, filename)

print("Search plots generated.")