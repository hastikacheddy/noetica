"""Grouped cross-validation with out-of-fold predictions and bootstrap CIs."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray
from scipy.stats import pearsonr

from noetica.decoders import Decoder
from noetica.evaluation import (
    bootstrap_ci,
    group_kfold,
    mean_columnwise_correlation,
    mse,
)
from noetica.representations import SensoryRepresentation


@dataclass
class CVResult:
    """Out-of-fold evaluation of one model."""

    model: str
    oof: NDArray[np.float64]
    mean_r: tuple[float, float, float]  # (estimate, ci_low, ci_high)
    mse: tuple[float, float, float]
    per_target_r: dict[str, tuple[float, float, float]] = field(default_factory=dict)
    fold_alphas: list[list[float]] = field(default_factory=list)  # [fold][target]


def out_of_fold(
    make_model: Callable[[], Decoder],
    X: SensoryRepresentation,
    Y: SensoryRepresentation,
    *,
    n_splits: int,
    seed: int,
) -> tuple[NDArray[np.float64], list[list[float]]]:
    """Fit on k-1 folds, predict the held-out fold; folds grouped by sample ID.

    Returns predictions aligned with ``Y.sample_ids`` and, for decoders that
    expose ``alphas_``, the per-target regularisation chosen in each fold.
    """
    if X.sample_ids != Y.sample_ids:
        raise ValueError("X and Y must share sample_ids in the same order")
    oof = np.full(Y.values.shape, np.nan)
    alphas: list[list[float]] = []
    ids = list(X.sample_ids)
    for train, test in group_kfold(ids, n_splits=n_splits, seed=seed):
        tr = [ids[i] for i in train]
        te = [ids[i] for i in test]
        model = make_model().fit(X.select(tr), Y.select(tr))
        oof[test] = model.predict(X.select(te)).values
        chosen = getattr(model, "alphas_", None)
        if chosen is not None:
            alphas.append([float(a) for a in chosen])
    if np.isnan(oof).any():
        raise RuntimeError("some samples received no out-of-fold prediction")
    return oof, alphas


def _pearson(a: NDArray[np.float64], b: NDArray[np.float64]) -> float:
    a, b = a.ravel(), b.ravel()
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return float("nan")
    return float(pearsonr(a, b).statistic)


def evaluate(
    name: str,
    oof: NDArray[np.float64],
    Y: SensoryRepresentation,
    targets: Sequence[str],
    *,
    n_boot: int,
    alpha: float,
    seed: int,
    fold_alphas: Sequence[Sequence[float]] = (),
    correlations: bool = True,
) -> CVResult:
    """Bootstrap (over molecules) CIs for mean r, MSE and per-target r.

    Set ``correlations=False`` for constant-per-fold baselines: their
    out-of-fold correlations reflect fold-mean differences only and are
    systematically negative, so they are reported as NaN instead.
    """
    y = Y.values
    nan = float("nan")
    nan3: tuple[float, float, float] = (nan, nan, nan)
    res = CVResult(
        model=name,
        oof=oof,
        mean_r=bootstrap_ci(
            mean_columnwise_correlation, y, oof, n_boot=n_boot, alpha=alpha, seed=seed
        )
        if correlations
        else nan3,
        mse=bootstrap_ci(mse, y, oof, n_boot=n_boot, alpha=alpha, seed=seed),
        fold_alphas=[list(f) for f in fold_alphas],
    )
    if correlations:
        for j, t in enumerate(targets):
            res.per_target_r[t] = bootstrap_ci(
                _pearson,
                y[:, j],
                oof[:, j],
                n_boot=n_boot,
                alpha=alpha,
                seed=seed,
            )
    return res
