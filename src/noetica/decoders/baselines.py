"""Reference decoders every new model must be compared against."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from noetica.decoders.base import Decoder


class MeanBaseline(Decoder):
    """Predict the training-set mean of each target for every input.

    Correlation-based metrics are undefined for this baseline (constant
    predictions); use error-based metrics (MSE/MAE) to compare against it.
    """

    name = "mean-baseline"

    def _fit(self, X: NDArray[np.float64], Y: NDArray[np.float64]) -> None:
        self.mean_ = Y.mean(axis=0)

    def _predict(self, X: NDArray[np.float64]) -> NDArray[np.float64]:
        return np.tile(self.mean_, (X.shape[0], 1))


class RidgeDecoder(Decoder):
    """Standardised multi-output ridge regression with internal CV over alpha.

    The scaler and alpha are fitted on training data only, so the decoder is
    leakage-safe when used with grouped splits.
    """

    name = "ridge"

    def __init__(
        self, alphas: Sequence[float] = (0.1, 1.0, 10.0, 100.0, 1000.0)
    ) -> None:
        self.alphas = tuple(alphas)

    def _fit(self, X: NDArray[np.float64], Y: NDArray[np.float64]) -> None:
        self.model_: Pipeline = make_pipeline(
            StandardScaler(), RidgeCV(alphas=self.alphas)
        )
        self.model_.fit(X, Y)

    def _predict(self, X: NDArray[np.float64]) -> NDArray[np.float64]:
        out = np.asarray(self.model_.predict(X), dtype=np.float64)
        return out.reshape(X.shape[0], -1)

    @property
    def alpha_(self) -> float:
        return float(self.model_[-1].alpha_)
