"""Response-model interface with mandatory predictive uncertainty."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
from numpy.typing import NDArray
from sklearn.linear_model import BayesianRidge

from noetica.provenance import DataOrigin
from noetica.representations import SensoryRepresentation


class ResponseModel(ABC):
    """Predict a (neural) response distribution for each stimulus.

    Every response model must return both a predictive mean and a predictive
    standard deviation. Point predictions without uncertainty are not accepted
    in NOETICA's neural-response work.
    """

    @abstractmethod
    def fit(
        self, X: SensoryRepresentation, Y: SensoryRepresentation
    ) -> ResponseModel: ...

    @abstractmethod
    def predict(
        self, X: SensoryRepresentation
    ) -> tuple[SensoryRepresentation, NDArray[np.float64]]:
        """Return ``(mean, std)``; ``std`` has the same shape as ``mean.values``."""


class BayesianLinearResponseModel(ResponseModel):
    """Independent Bayesian ridge regression per response channel.

    A transparent baseline: its uncertainty reflects linear-Gaussian
    assumptions only and will be miscalibrated under model misspecification.
    Calibrate before trusting.
    """

    def fit(
        self, X: SensoryRepresentation, Y: SensoryRepresentation
    ) -> BayesianLinearResponseModel:
        if X.sample_ids != Y.sample_ids:
            raise ValueError("X and Y must share sample_ids in the same order")
        self.models_ = [
            BayesianRidge().fit(X.values, Y.values[:, j]) for j in range(Y.n_features)
        ]
        self._template = Y
        return self

    def predict(
        self, X: SensoryRepresentation
    ) -> tuple[SensoryRepresentation, NDArray[np.float64]]:
        if not hasattr(self, "models_"):
            raise RuntimeError("model is not fitted")
        means, stds = [], []
        for m in self.models_:
            mu, sd = m.predict(X.values, return_std=True)
            means.append(mu)
            stds.append(sd)
        mean = SensoryRepresentation(
            np.column_stack(means),
            modality=self._template.modality,
            origin=DataOrigin.PREDICTED,
            sample_ids=X.sample_ids,
            feature_names=self._template.feature_names,
            space=self._template.space,
            metadata={"model": "bayesian-linear"},
        )
        return mean, np.column_stack(stds).astype(np.float64)
