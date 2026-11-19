"""Grouped splits that prevent the most common leakage modes.

In olfaction the unit of generalisation is usually the *molecule* (a model
must predict unseen molecules), and in cross-subject work it is the *subject*.
Rows sharing a group (e.g. the same molecule rated by several subjects, or
the same molecule at two concentrations) must never straddle train and test.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence

import numpy as np
from numpy.typing import NDArray
from sklearn.model_selection import GroupKFold, GroupShuffleSplit


class LeakageError(AssertionError):
    """Raised when train and test share a group."""


def assert_disjoint(train_groups: Sequence[str], test_groups: Sequence[str]) -> None:
    overlap = set(train_groups) & set(test_groups)
    if overlap:
        raise LeakageError(
            f"{len(overlap)} groups in both train and test, e.g. {sorted(overlap)[:5]}"
        )


def group_train_test_split(
    groups: Sequence[str], *, test_size: float = 0.2, seed: int
) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Return ``(train_idx, test_idx)`` with no group in both."""
    g = np.asarray(groups)
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=seed)
    train, test = next(splitter.split(np.zeros(len(g)), groups=g))
    assert_disjoint(g[train].tolist(), g[test].tolist())
    return train.astype(np.int64), test.astype(np.int64)


def group_kfold(
    groups: Sequence[str], *, n_splits: int = 5, seed: int | None = None
) -> Iterator[tuple[NDArray[np.int64], NDArray[np.int64]]]:
    """Grouped K-fold.

    Without ``seed`` the fold assignment is a deterministic function of the
    group labels. With ``seed`` the groups are shuffled reproducibly first.
    """
    g = np.asarray(groups)
    kf = (
        GroupKFold(n_splits=n_splits)
        if seed is None
        else GroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    )
    for train, test in kf.split(np.zeros(len(g)), groups=g):
        assert_disjoint(g[train].tolist(), g[test].tolist())
        yield train.astype(np.int64), test.astype(np.int64)
