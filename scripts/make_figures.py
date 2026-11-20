"""Render README figures from committed experiment results (no recomputation).

Usage (from the repository root, needs the ``viz`` extra):
    python scripts/make_figures.py

Reads experiments/olfactory/results/{exp-olf-001,-002,-003,ana-olf-001} and
writes PNGs to papers/figures/. Every number drawn comes from those files.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "experiments/olfactory/results"
OUT = ROOT / "papers/figures"

# Validated categorical slots 1-3 (light mode); aqua < 3:1 contrast, so every
# series also has its own marker shape and a direct label.
SURFACE, INK, INK_2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514b", "#8a897f", "#e6e5e0"
INPUTS = [
    ("fingerprints", "exp-olf-001", "Morgan fingerprints", "#2a78d6", "o"),
    ("descriptors", "exp-olf-002", "RDKit descriptors", "#eb6834", "s"),
    ("combined", "exp-olf-003", "Combined", "#1baf7a", "^"),
]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _style(ax: plt.Axes) -> None:
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=INK_2, labelsize=9, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _fig(w: float, h: float) -> tuple[plt.Figure, plt.Axes]:
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    return fig, ax


def fig_model_comparison() -> Path:
    fig, ax = _fig(7.2, 2.6)
    ceiling = None
    for i, (_, exp, _label, color, marker) in enumerate(INPUTS):
        m = json.loads((RES / exp / "run_record.json").read_text(encoding="utf-8"))[
            "metrics"
        ]
        est, lo, hi = (
            m["ridge_mean_r"],
            m["ridge_mean_r_ci_low"],
            m["ridge_mean_r_ci_high"],
        )
        ceiling = m["retest_mean_r"]
        y = len(INPUTS) - 1 - i
        ax.plot([lo, hi], [y, y], color=color, linewidth=2, solid_capstyle="round")
        ax.plot(
            est,
            y,
            marker=marker,
            markersize=8,
            color=color,
            markeredgecolor=SURFACE,
            markeredgewidth=2,
        )
        ax.annotate(
            f"{est:.3f}  [{lo:.3f}, {hi:.3f}]",
            (hi, y),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=INK,
        )
    assert ceiling is not None
    ax.axvline(ceiling, color=MUTED, linewidth=1, linestyle=(0, (3, 3)))
    ax.annotate(
        f"test–retest ceiling ≈ {ceiling:.2f}\n(rough: 40 pairs)",
        (ceiling, 2.45),
        xytext=(-6, 0),
        textcoords="offset points",
        ha="right",
        va="top",
        fontsize=8,
        color=INK_2,
    )
    ax.set_yticks(range(len(INPUTS)), [i[2] for i in reversed(INPUTS)], color=INK)
    ax.set_xlim(0.30, 0.66)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel(
        "Mean Pearson r across 23 targets (held-out molecules, 95% CI)",
        fontsize=9,
        color=INK_2,
    )
    ax.set_title(
        "Ridge regression: molecular input → odour perception",
        loc="left",
        fontsize=11,
        color=INK,
        pad=10,
    )
    fig.tight_layout()
    path = OUT / "model_comparison.png"
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return path


def fig_per_target() -> Path:
    data = {
        name: {r["target"]: r for r in _rows(RES / exp / "per_target.csv")}
        for name, exp, *_ in INPUTS
    }
    targets = sorted(
        data["combined"], key=lambda t: float(data["combined"][t]["ridge_r"])
    )
    fig, ax = _fig(7.2, 7.6)
    for name, _, label, color, marker in INPUTS:
        xs = [float(data[name][t]["ridge_r"]) for t in targets]
        ax.scatter(
            xs,
            range(len(targets)),
            marker=marker,
            s=46,
            color=color,
            edgecolors=SURFACE,
            linewidths=1.5,
            label=label,
            zorder=3,
        )
    retest = [float(data["combined"][t]["retest_r"]) for t in targets]
    ax.scatter(
        retest,
        range(len(targets)),
        marker="|",
        s=90,
        color=MUTED,
        linewidths=1.5,
        label="Test–retest r (rough ceiling)",
        zorder=2,
    )
    ax.set_yticks(
        range(len(targets)), [t.title() for t in targets], color=INK, fontsize=8.5
    )
    ax.grid(axis="y", color=GRID, linewidth=0.5)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Pearson r on held-out molecules", fontsize=9, color=INK_2)
    ax.set_title(
        "Per-target accuracy by input (sorted by combined input)",
        loc="left",
        fontsize=11,
        color=INK,
        pad=10,
    )
    leg = ax.legend(
        loc="lower right", fontsize=8.5, frameon=True, facecolor=SURFACE, edgecolor=GRID
    )
    for text in leg.get_texts():
        text.set_color(INK)
    fig.tight_layout()
    path = OUT / "per_target.png"
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return path


def fig_paired() -> Path:
    rows = [r for r in _rows(RES / "ana-olf-001/paired.csv") if r["metric"] == "mean_r"]
    names = {n: lab for n, _, lab, *_ in INPUTS}
    fig, ax = _fig(7.2, 2.6)
    for i, r in enumerate(rows):
        y = len(rows) - 1 - i
        d = float(r["diff"])
        # Outer thin whisker: Bonferroni-adjusted CI (the decision interval).
        ax.plot(
            [float(r["ci98.33_low"]), float(r["ci98.33_high"])],
            [y, y],
            color=INK_2,
            linewidth=1.2,
            solid_capstyle="round",
        )
        # Inner thick bar: unadjusted 95% CI.
        ax.plot(
            [float(r["ci95_low"]), float(r["ci95_high"])],
            [y, y],
            color=MUTED,
            linewidth=4,
            solid_capstyle="round",
        )
        ax.plot(
            d,
            y,
            marker="D",
            markersize=7,
            color=INK,
            markeredgecolor=SURFACE,
            markeredgewidth=1.5,
        )
        ax.annotate(
            f"{d:+.3f}  {r['verdict']}",
            (float(r["ci98.33_high"]), y),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=INK,
        )
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(
        range(len(rows)),
        [f"{names[r['a']]} − {names[r['b']]}" for r in reversed(rows)],
        color=INK,
        fontsize=9,
    )
    ax.set_xlim(-0.04, 0.10)
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel(
        "Paired Δ mean r · thick: 95% CI · thin: adjusted 98.33% CI",
        fontsize=9,
        color=INK_2,
    )
    ax.set_title(
        "ANA-OLF-001: paired bootstrap over the same molecules",
        loc="left",
        fontsize=11,
        color=INK,
        pad=10,
    )
    fig.tight_layout()
    path = OUT / "paired_differences.png"
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)
    return path


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for path in (fig_model_comparison(), fig_per_target(), fig_paired()):
        print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
