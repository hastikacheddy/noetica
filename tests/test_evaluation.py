from __future__ import annotations

import numpy as np
import pytest

from noetica.evaluation import (
    LeakageError,
    assert_disjoint,
    bootstrap_ci,
    group_kfold,
    group_train_test_split,
    mean_columnwise_correlation,
    mse,
)


def test_grouped_split_is_disjoint_and_reproducible() -> None:
    groups = [f"mol{i // 3}" for i in range(90)]  # 3 rows per molecule
    tr1, te1 = group_train_test_split(groups, seed=0)
    _, te2 = group_train_test_split(groups, seed=0)
    np.testing.assert_array_equal(te1, te2)
    g = np.array(groups)
    assert not set(g[tr1]) & set(g[te1])
    assert len(tr1) + len(te1) == 90


def test_group_kfold_covers_all_rows() -> None:
    groups = [f"s{i % 7}" for i in range(70)]
    seen = np.concatenate([te for _, te in group_kfold(groups, n_splits=7)])
    assert sorted(seen.tolist()) == list(range(70))


def test_leakage_detected() -> None:
    with pytest.raises(LeakageError):
        assert_disjoint(["a", "b"], ["b", "c"])


def test_metrics() -> None:
    y = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 7.0]])
    assert mse(y, y) == 0.0
    assert mean_columnwise_correlation(y, y) == pytest.approx(1.0)
    assert np.isnan(mean_columnwise_correlation(y, np.ones_like(y)))


def test_bootstrap_ci_brackets_estimate(rng: np.random.Generator) -> None:
    y = rng.normal(size=(200, 1))
    p = y + 0.5 * rng.normal(size=y.shape)
    est, lo, hi = bootstrap_ci(mse, y, p, n_boot=300, seed=1)
    assert lo <= est <= hi
    assert bootstrap_ci(mse, y, p, n_boot=300, seed=1) == (est, lo, hi)
