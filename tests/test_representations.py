from __future__ import annotations

import numpy as np
import pytest

from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation, concatenate, hstack


def _rep(
    values: np.ndarray, origin: DataOrigin, prefix: str = "s"
) -> SensoryRepresentation:
    return SensoryRepresentation(
        values,
        modality=Modality.OLFACTORY,
        origin=origin,
        sample_ids=[f"{prefix}{i}" for i in range(len(values))],
    )


def test_validation() -> None:
    with pytest.raises(ValueError):
        _rep(np.zeros(3), DataOrigin.SYNTHETIC)
    with pytest.raises(ValueError):
        _rep(np.array([[np.nan]]), DataOrigin.SYNTHETIC)
    with pytest.raises(ValueError):
        SensoryRepresentation(
            np.zeros((2, 1)),
            modality=Modality.OLFACTORY,
            origin=DataOrigin.SYNTHETIC,
            sample_ids=["a", "a"],
        )


def test_immutable(synthetic_rep: SensoryRepresentation) -> None:
    with pytest.raises(ValueError):
        synthetic_rep.values[0, 0] = 1.0


def test_select_preserves_order(synthetic_rep: SensoryRepresentation) -> None:
    sub = synthetic_rep.select(["mol3", "mol1"])
    np.testing.assert_array_equal(sub.values[0], synthetic_rep.values[3])
    assert sub.sample_ids == ("mol3", "mol1")
    with pytest.raises(KeyError):
        synthetic_rep.select(["missing"])


def test_concatenate_refuses_mixed_origin() -> None:
    a = _rep(np.ones((2, 2)), DataOrigin.MEASURED, "a")
    b = _rep(np.ones((2, 2)), DataOrigin.PREDICTED, "b")
    with pytest.raises(ValueError, match="mix origins"):
        concatenate([a, b])
    mixed = concatenate([a, b], allow_mixed_origin=True)
    assert mixed.origin is DataOrigin.PREDICTED
    assert mixed.n_samples == 4


def test_hstack_joins_columns_and_tracks_parts() -> None:
    a = SensoryRepresentation(
        np.ones((3, 2)), modality=Modality.MOLECULAR, origin=DataOrigin.DERIVED,
        sample_ids=["x", "y", "z"], space="fp",
    )  # fmt: skip
    b = SensoryRepresentation(
        np.zeros((3, 1)), modality=Modality.MOLECULAR, origin=DataOrigin.DERIVED,
        sample_ids=["x", "y", "z"], feature_names=["MolWt"], space="desc",
    )  # fmt: skip
    j = hstack([a, b])
    assert j.values.shape == (3, 3)
    assert j.feature_names == ("fp:0", "fp:1", "desc:MolWt")
    assert j.space == "fp+desc" and j.metadata["parts"] == {"fp": 2, "desc": 1}
    assert j.origin is DataOrigin.DERIVED
    with pytest.raises(ValueError):
        hstack([a, b.select(["z", "y", "x"])])
    with pytest.raises(ValueError):
        hstack([a])
