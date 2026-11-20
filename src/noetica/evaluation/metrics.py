"""Metrics with bootstrap uncertainty.

Point estimates are never reported alone: use :func:`bootstrap_ci`.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy.stats import pearsonr, spearmanr

Metric = Callable[[NDArray[np.float64], NDArray[np.float64]], float]


def _2d(a: NDArray[np.float64]) -> NDArray[np.float64]:
    a = np.asarray(a, dtype=np.float64)
    return a.reshape(-1, 1) if a.ndim == 1 else a


def mse(y_true: NDArray[np.float64], y_pred: NDArray[np.float64]) -> float:
    t, p = _2d(y_true), _2d(y_pred)
    if t.shape != p.shape:
        raise ValueError(f"shape mismatch {t.shape} vs {p.shape}")
    return float(np.mean((t - p) ** 2))


def mean_columnwise_correlation(
    y_true: NDArray[np.float64],
    y_pred: NDArray[np.float64],
    method: Literal["pearson", "spearman"] = "pearson",
) -> float:
    """Mean over target columns of the across-sample correlation.

    Columns where either input is constant are skipped (correlation
    undefined); returns NaN if every column is skipped.
    """
    t, p = _2d(y_true), _2d(y_pred)
    if t.shape != p.shape:
        raise ValueError(f"shape mismatch {t.shape} vs {p.shape}")
    fn = pearsonr if method == "pearson" else spearmanr
    rs = [
        float(fn(t[:, j], p[:, j]).statistic)
        for j in range(t.shape[1])
        if np.ptp(t[:, j]) > 0 and np.ptp(p[:, j]) > 0
    ]
    return float(np.mean(rs)) if rs else float("nan")


def bootstrap_ci(
    metric: Metric,
    y_true: NDArray[np.float64],
    y_pred: NDArray[np.float64],
    *,
    n_boot: int = 1000,
    alpha: float = 0.05,
    seed: int,
) -> tuple[float, float, float]:
    """Percentile bootstrap over samples (rows): ``(estimate, low, high)``.

    Note: when rows are not independent (e.g. repeated molecules across
    subjects) resample *groups* instead; this function assumes i.i.d. rows.
    """
    t, p = _2d(y_true), _2d(y_pred)
    rng = np.random.default_rng(seed)
    n = t.shape[0]
    stats = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        stats[b] = metric(t[idx], p[idx])
    stats = stats[np.isfinite(stats)]
    lo, hi = np.quantile(stats, [alpha / 2, 1 - alpha / 2])
    return metric(t, p), float(lo), float(hi)


def paired_bootstrap_diff(
    metric: Metric,
    y_true: NDArray[np.float64],
    pred_a: NDArray[np.float64],
    pred_b: NDArray[np.float64],
    *,
    n_boot: int = 5000,
    alphas: tuple[float, ...] = (0.05,),
    seed: int,
) -> dict[str, float]:
    """Paired percentile bootstrap of ``metric(a) - metric(b)`` over rows.

    Both models are scored on the *same* resampled rows in every replicate,
    so variation shared by the two models (which molecules happen to be
    drawn) cancels. This is more sensitive than checking whether two
    separate CIs overlap.

    Returns the observed difference, a CI for each level in ``alphas`` (keys
    ``ci{level}_low`` / ``ci{level}_high``, level as a percentage), and
    ``frac_le_zero``: the fraction of replicates in which ``a`` did not beat
    ``b``. Rows are assumed i.i.d.
    """
    t, a, b = _2d(y_true), _2d(pred_a), _2d(pred_b)
    if not (t.shape == a.shape == b.shape):
        raise ValueError(f"shape mismatch {t.shape}, {a.shape}, {b.shape}")
    rng = np.random.default_rng(seed)
    n = t.shape[0]
    diffs = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        diffs[i] = metric(t[idx], a[idx]) - metric(t[idx], b[idx])
    diffs = diffs[np.isfinite(diffs)]
    out = {
        "diff": metric(t, a) - metric(t, b),
        "frac_le_zero": float(np.mean(diffs <= 0)),
        "n_boot_finite": float(diffs.size),
    }
    for al in alphas:
        lo, hi = np.quantile(diffs, [al / 2, 1 - al / 2])
        key = f"{100 * (1 - al):.4g}"
        out[f"ci{key}_low"] = float(lo)
        out[f"ci{key}_high"] = float(hi)
    return out
