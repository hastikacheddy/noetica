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
    leakage-safe when used with grouped splits. Alpha is chosen by RidgeCV's
    efficient leave-one-out criterion within the training data, either shared
    across all targets (default) or separately per target.
    """

    name = "ridge"

    def __init__(
        self,
        alphas: Sequence[float] = (0.1, 1.0, 10.0, 100.0, 1000.0),
        *,
        alpha_per_target: bool = False,
    ) -> None:
        self.alphas = tuple(alphas)
        self.alpha_per_target = alpha_per_target

    def _fit(self, X: NDArray[np.float64], Y: NDArray[np.float64]) -> None:
        self.n_targets_ = Y.shape[1]
        self.model_: Pipeline = make_pipeline(
            StandardScaler(),
            RidgeCV(alphas=self.alphas, alpha_per_target=self.alpha_per_target),
        )
        self.model_.fit(X, Y)

    def _predict(self, X: NDArray[np.float64]) -> NDArray[np.float64]:
        out = np.asarray(self.model_.predict(X), dtype=np.float64)
        return out.reshape(X.shape[0], -1)

    @property
    def alphas_(self) -> NDArray[np.float64]:
        """Chosen alpha for each target (identical values when shared)."""
        a = np.atleast_1d(np.asarray(self.model_[-1].alpha_, dtype=np.float64))
        return np.broadcast_to(a, (self.n_targets_,)).copy()

    @property
    def alpha_(self) -> float:
        """The shared alpha; only defined when ``alpha_per_target`` is False."""
        if self.alpha_per_target:
            raise AttributeError("alpha_ is per target; use alphas_")
        return float(self.model_[-1].alpha_)
