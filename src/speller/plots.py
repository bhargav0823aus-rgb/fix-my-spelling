"""Draw the distance table for one typo, and the results."""
import json
from pathlib import Path

from .distance import table

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, ORANGE, GREEN, PURPLE, GREY = "#2563a8", "#c2571a", "#2e7d4f", "#7b4aa3", "#8a8a8a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "figure.dpi": 150})


def draw_table(wrong, right, path):
    cells, step = table(wrong, right)
    i, j, route = len(wrong), len(right), {(len(wrong), len(right))}
    while i or j:  # walk back from the last cell to the first
        s = step[i][j]
        i, j = i - {"insert": 0, "swap": 2}.get(s, 1), j - {"delete": 0, "swap": 2}.get(s, 1)
        route.add((i, j))
    fig, ax = plt.subplots(figsize=(0.62 * (len(right) + 2), 0.55 * (len(wrong) + 2)))
    for r, row in enumerate(cells):
        for c, value in enumerate(row):
            on = (r, c) in route
            ax.add_patch(plt.Rectangle((c, r), 1, 1, facecolor="#dbe8f8" if on else "white", edgecolor="#bbbbbb"))
            ax.text(c + 0.5, r + 0.5, f"{value:g}", ha="center", va="center", fontweight="bold" if on else "normal")
    for c, letter in enumerate(right, 1):
        ax.text(c + 0.5, -0.3, letter, ha="center", va="center", color=BLUE, fontsize=12)
    for r, letter in enumerate(wrong, 1):
        ax.text(-0.3, r + 0.5, letter, ha="center", va="center", color=ORANGE, fontsize=12)
    ax.set(xlim=(-0.7, len(right) + 1.1), ylim=(len(wrong) + 1.1, -0.7), aspect="equal")
    ax.axis("off")
    fig.savefig(path, bbox_inches="tight")


def main():
    draw_table("thier", "their", "images/distance-table.png")
    m = json.loads(Path("results/metrics.json").read_text())
    names = {"simple": "Most common word\nat the smallest distance", "tuned": "Noisy channel with\nlearned slip costs"}
    fig, ax = plt.subplots(figsize=(7.5, 3))
    for n, (file, label, colour) in enumerate((("first_file", "270 typos used for tuning", "#b9cfe8"), ("second_file", "400 new typos", BLUE))):
        bars = ax.barh([i + (0.2 if n == 0 else -0.2) for i in range(2)], [m[file][k] * 100 for k in names], 0.36, color=colour, label=label)
        ax.bar_label(bars, fmt="%.1f%%", padding=4)
    ax.set_yticks(range(2), names.values())
    ax.set(xlabel="Typos fixed correctly", xlim=(0, 100))
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, 1.18), ncol=2)
    fig.tight_layout()
    fig.savefig("results/scores.png")


if __name__ == "__main__":
    main()
