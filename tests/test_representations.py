from __future__ import annotations

import numpy as np
import pytest

from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation, concatenate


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
