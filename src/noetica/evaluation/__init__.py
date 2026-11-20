"""Leakage-safe splitting and uncertainty-aware metrics."""

from noetica.evaluation.metrics import (
    bootstrap_ci,
    mean_columnwise_correlation,
    mse,
    paired_bootstrap_diff,
)
from noetica.evaluation.splits import (
    LeakageError,
    assert_disjoint,
    group_kfold,
    group_train_test_split,
)

__all__ = [
    "LeakageError",
    "assert_disjoint",
    "bootstrap_ci",
    "group_kfold",
    "group_train_test_split",
    "mean_columnwise_correlation",
    "mse",
    "paired_bootstrap_diff",
]
