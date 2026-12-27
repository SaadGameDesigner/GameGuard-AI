"""Eight figures for the approved GameGuard comparison."""

import os
from pathlib import Path

os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parents[1] / ".tmp/matplotlib")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns


COLORS = ["#296493", "#C05B22"]
NAMES = ["Original", "Preprocessed"]


def plot_results(folder, data, primary, metrics, categories):
    folder.mkdir(exist_ok=True, parents=True)
    sns.set_theme(style="whitegrid", context="notebook", font="DejaVu Sans")

    def save(ax, name, title, xlabel, ylabel):
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        ax.title.set_fontweight("bold")
        ax.figure.tight_layout(pad=1.5)
        ax.figure.savefig(folder / f"{name}.png", dpi=300, bbox_inches="tight")
        plt.close(ax.figure)

    _, ax = plt.subplots(figsize=(6, 4))
    counts = primary.expected_toxicity.value_counts().reindex([0, 1], fill_value=0)
    bars = ax.bar(["Non-toxic", "Toxic"], counts, color=COLORS[0])
    ax.bar_label(bars, padding=3)
    ax.margins(y=0.15)
    save(ax, "01_label_distribution", "Approved primary labels (n = 132)", "Overall label", "Messages")

    _, ax = plt.subplots(figsize=(8, 6))
    counts = data.category.value_counts().sort_values()
    bars = ax.barh(counts.index.str.replace("_", " "), counts, color=COLORS[0])
    ax.bar_label(bars, padding=3)
    ax.margins(x=0.12)
    save(ax, "02_category_distribution", "All approved messages (n = 150)", "Messages", "Category")

    for i, name in enumerate(NAMES, start=3):
        row = metrics.loc[name.lower()]
        matrix = np.array([[row.tn, row.fp], [row.fn, row.tp]], dtype=int)
        _, ax = plt.subplots(figsize=(6, 4.5))
        labels = ["Non-toxic", "Toxic"]
        sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", vmin=0, vmax=69,
                    square=True, cbar_kws={"label": "Messages"}, xticklabels=labels,
                    yticklabels=labels, ax=ax)
        save(ax, f"0{i}_{name.lower()}_confusion", f"{name} confusion matrix (n = 132)",
             "Predicted label", "Approved label")

    pair = metrics.loc[["original", "preprocessed"]].T
    pair.columns = NAMES
    ax = pair.loc[["accuracy", "precision", "recall", "f1"]].mul(100).plot.bar(
        color=COLORS, rot=0, figsize=(8, 4.5))
    ax.set_ylim(0, 106)
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f", fontsize=8)
    save(ax, "05_metrics", "Overall toxicity detection (n = 132)", "Metric", "Score (%)")

    by_category = categories[["original_accuracy", "preprocessed_accuracy"]].mul(100).copy()
    by_category.columns = NAMES
    by_category.index = by_category.index.str.replace("_", " ")
    ax = by_category.plot.barh(color=COLORS, figsize=(9, 6.5), width=0.75)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2)
    save(ax, "06_category_accuracy", "Accuracy within each category (12 messages each)",
         "Correctly classified (%)", "Category")

    _, ax = plt.subplots(figsize=(7, 4))
    counts = primary.outcome.value_counts().reindex(
        ["Both correct", "Both incorrect", "Corrected", "Made incorrect"], fill_value=0)
    bars = ax.barh(counts.index, counts, color=COLORS[0])
    ax.bar_label(bars, padding=3)
    ax.margins(x=0.15)
    save(ax, "07_prediction_changes", "Paired classification outcomes (n = 132)", "Messages", "")

    timing = pair.loc[["mean_ms", "median_ms"]].copy()
    timing.index = ["Mean", "Median"]
    ax = timing.plot.bar(color=COLORS, rot=0, figsize=(7, 4.5))
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f", padding=2)
    ax.margins(y=0.20)
    save(ax, "08_inference_time", "CPU time per primary message", "Statistic", "Milliseconds")
