"""Orthogonal Procrustes alignment.

The single-pair building block of hyperalignment (Haxby et al., 2011,
doi:10.1016/j.neuron.2011.08.026): find the rotation ``R`` minimising
``||X R - Y||_F`` over samples (stimuli) shared by both representations.
Must be fitted on training stimuli only and evaluated on held-out stimuli.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from scipy.linalg import orthogonal_procrustes

from noetica.provenance import DataOrigin
from noetica.representations import SensoryRepresentation


class ProcrustesAligner:
    """Rotate a source representation into a target representation's space."""

    def __init__(self, *, center: bool = True, scale: bool = False) -> None:
        self.center = center
        self.scale = scale

    def fit(
        self, source: SensoryRepresentation, target: SensoryRepresentation
    ) -> ProcrustesAligner:
        if source.n_features != target.n_features:
            raise ValueError(
                "Procrustes requires equal dimensionality; reduce both first "
                f"({source.n_features} vs {target.n_features})"
            )
        shared = [s for s in source.sample_ids if s in set(target.sample_ids)]
        if len(shared) < source.n_features:
            raise ValueError(
                f"need >= n_features ({source.n_features}) shared samples, "
                f"got {len(shared)}"
            )
        X = source.select(shared).values
        Y = target.select(shared).values
        self.mu_x_ = X.mean(axis=0) if self.center else np.zeros(X.shape[1])
        self.mu_y_ = Y.mean(axis=0) if self.center else np.zeros(Y.shape[1])
        Xc, Yc = X - self.mu_x_, Y - self.mu_y_
        R, s = orthogonal_procrustes(Xc, Yc)
        self.rotation_: NDArray[np.float64] = R
        self.scale_ = float(s / np.sum(Xc**2)) if self.scale else 1.0
        self.target_space_ = target.space
        self.n_fit_samples_ = len(shared)
        return self

    def transform(self, source: SensoryRepresentation) -> SensoryRepresentation:
        if not hasattr(self, "rotation_"):
            raise RuntimeError("ProcrustesAligner is not fitted")
        Z = self.scale_ * (source.values - self.mu_x_) @ self.rotation_ + self.mu_y_
        origin = (
            source.origin
            if source.origin in (DataOrigin.PREDICTED, DataOrigin.SYNTHETIC)
            else DataOrigin.DERIVED
        )
        return source.with_values(Z, origin=origin, space=self.target_space_)
