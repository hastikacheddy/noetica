from __future__ import annotations

import numpy as np
import pytest
from scipy.stats import ortho_group

from noetica.alignment import ProcrustesAligner, compare_rdms
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation


def _pair(
    rng: np.random.Generator, noise: float
) -> tuple[SensoryRepresentation, SensoryRepresentation]:
    """Synthetic 'subject B = rotated subject A + noise'."""
    X = rng.normal(size=(60, 5))
    R = ortho_group.rvs(5, random_state=7)
    Y = X @ R + noise * rng.normal(size=X.shape)
    ids = [f"odor{i}" for i in range(60)]
    kw = {
        "modality": Modality.NEURAL,
        "origin": DataOrigin.SYNTHETIC,
        "sample_ids": ids,
    }
    return (
        SensoryRepresentation(X, space="subjA", **kw),  # type: ignore[arg-type]
        SensoryRepresentation(Y, space="subjB", **kw),  # type: ignore[arg-type]
    )


def test_procrustes_recovers_rotation_on_held_out(rng: np.random.Generator) -> None:
    a, b = _pair(rng, noise=0.01)
    train, test = list(a.sample_ids[:40]), list(a.sample_ids[40:])
    aligner = ProcrustesAligner().fit(a.select(train), b.select(train))
    aligned = aligner.transform(a.select(test))
    err = np.mean((aligned.values - b.select(test).values) ** 2)
    assert err < 1e-3
    assert aligned.space == "subjB"
    assert aligned.origin is DataOrigin.SYNTHETIC  # never upgraded


def test_procrustes_requires_enough_samples(rng: np.random.Generator) -> None:
    a, b = _pair(rng, 0.0)
    with pytest.raises(ValueError):
        ProcrustesAligner().fit(
            a.select(["odor0", "odor1"]), b.select(["odor0", "odor1"])
        )


def test_rsa_invariant_to_rotation(rng: np.random.Generator) -> None:
    a, b = _pair(rng, noise=0.0)
    assert compare_rdms(a, b, metric="euclidean") == pytest.approx(1.0)
