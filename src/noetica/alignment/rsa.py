"""Representational similarity analysis (Kriegeskorte et al., 2008,
doi:10.3389/neuro.06.004.2008).

RSA compares representational *geometry* rather than coordinates, so it can
relate spaces of different dimensionality (molecular, perceptual, neural)
without fitting a mapping.
"""

from __future__ import annotations

from typing import Literal

import numpy as np
from numpy.typing import NDArray
from scipy.spatial.distance import pdist
from scipy.stats import pearsonr, spearmanr

from noetica.representations import SensoryRepresentation


def representational_dissimilarity(
    rep: SensoryRepresentation, metric: str = "correlation"
) -> NDArray[np.float64]:
    """Condensed RDM (upper triangle, length ``n*(n-1)/2``) over samples."""
    if rep.n_samples < 3:
        raise ValueError("need at least 3 samples for an RDM")
    return np.asarray(pdist(rep.values, metric=metric), dtype=np.float64)


def compare_rdms(
    a: SensoryRepresentation,
    b: SensoryRepresentation,
    *,
    metric: str = "correlation",
    method: Literal["spearman", "pearson"] = "spearman",
) -> float:
    """Second-order similarity between two representations of the same stimuli.

    Rows are matched by ``sample_ids``; only shared samples are used.
    """
    shared = [s for s in a.sample_ids if s in set(b.sample_ids)]
    ra = representational_dissimilarity(a.select(shared), metric)
    rb = representational_dissimilarity(b.select(shared), metric)
    if method == "spearman":
        return float(spearmanr(ra, rb).statistic)
    return float(pearsonr(ra, rb).statistic)
