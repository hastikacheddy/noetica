from __future__ import annotations

import numpy as np
import pytest

from noetica.decoders import MeanBaseline, RidgeDecoder
from noetica.neural_models import BayesianLinearResponseModel
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation


def _xy(
    rng: np.random.Generator,
) -> tuple[SensoryRepresentation, SensoryRepresentation]:
    X = rng.normal(size=(80, 10))
    W = rng.normal(size=(10, 3))
    Y = X @ W + 0.1 * rng.normal(size=(80, 3))
    ids = [f"m{i}" for i in range(80)]
    return (
        SensoryRepresentation(
            X, modality=Modality.MOLECULAR, origin=DataOrigin.SYNTHETIC, sample_ids=ids
        ),
        SensoryRepresentation(
            Y, modality=Modality.OLFACTORY, origin=DataOrigin.SYNTHETIC, sample_ids=ids
        ),
    )


def test_mean_baseline(rng: np.random.Generator) -> None:
    X, Y = _xy(rng)
    pred = MeanBaseline().fit(X, Y).predict(X)
    np.testing.assert_allclose(pred.values, np.tile(Y.values.mean(0), (80, 1)))
    assert pred.origin is DataOrigin.PREDICTED


def test_ridge_beats_baseline(rng: np.random.Generator) -> None:
    X, Y = _xy(rng)
    ridge_err = np.mean((RidgeDecoder().fit(X, Y).predict(X).values - Y.values) ** 2)
    base_err = np.mean((MeanBaseline().fit(X, Y).predict(X).values - Y.values) ** 2)
    assert ridge_err < 0.1 * base_err


def test_decoder_rejects_misaligned(rng: np.random.Generator) -> None:
    X, Y = _xy(rng)
    with pytest.raises(ValueError):
        RidgeDecoder().fit(X, Y.select(list(reversed(Y.sample_ids))))
    with pytest.raises(RuntimeError):
        RidgeDecoder().predict(X)


def test_response_model_returns_uncertainty(rng: np.random.Generator) -> None:
    X, Y = _xy(rng)
    mean, std = BayesianLinearResponseModel().fit(X, Y).predict(X)
    assert std.shape == mean.values.shape
    assert np.all(std > 0)
    assert mean.origin is DataOrigin.PREDICTED
