"""Decoder interface."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
from numpy.typing import NDArray

from noetica.provenance import DataOrigin
from noetica.representations import SensoryRepresentation


class Decoder(ABC):
    """Learn ``f: X -> Y`` between two aligned representations.

    ``fit`` requires that ``X`` and ``Y`` have identical ``sample_ids`` in the
    same order; outputs of ``predict`` are always labelled ``PREDICTED``.
    """

    name: str = "decoder"

    def fit(self, X: SensoryRepresentation, Y: SensoryRepresentation) -> Decoder:
        if X.sample_ids != Y.sample_ids:
            raise ValueError("X and Y must share sample_ids in the same order")
        self._target_template = Y
        self._fit(X.values, Y.values)
        return self

    def predict(self, X: SensoryRepresentation) -> SensoryRepresentation:
        if not hasattr(self, "_target_template"):
            raise RuntimeError(f"{type(self).__name__} is not fitted")
        tpl = self._target_template
        return SensoryRepresentation(
            self._predict(X.values),
            modality=tpl.modality,
            origin=DataOrigin.PREDICTED,
            sample_ids=X.sample_ids,
            feature_names=tpl.feature_names,
            space=tpl.space,
            metadata={"decoder": self.name, "input_space": X.space},
        )

    @abstractmethod
    def _fit(self, X: NDArray[np.float64], Y: NDArray[np.float64]) -> None: ...

    @abstractmethod
    def _predict(self, X: NDArray[np.float64]) -> NDArray[np.float64]: ...
