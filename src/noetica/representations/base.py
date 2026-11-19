"""Core representation container.

A :class:`SensoryRepresentation` is a matrix of ``n_samples x n_features``
values plus the metadata needed to interpret it honestly: which modality, what
epistemic origin (measured/predicted/synthetic/derived), and stable sample
identifiers used for leakage-safe splitting and cross-subject alignment.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from noetica.provenance import DataOrigin, Modality


@dataclass(frozen=True, eq=False)
class SensoryRepresentation:
    """An immutable, provenance-tagged representation matrix.

    Parameters
    ----------
    values
        Array of shape ``(n_samples, n_features)``; must be finite.
    modality
        Sensory/recording modality.
    origin
        Epistemic status of ``values``.
    sample_ids
        One unique identifier per row (e.g. molecule CID, stimulus ID).
        Defaults to ``"0".."n-1"``.
    feature_names
        Optional names, one per column.
    space
        Name of the representational space (e.g. ``"dream-21-descriptors"``,
        ``"morgan-2048"``). Representations from different spaces must not be
        compared without an explicit alignment step.
    """

    values: NDArray[np.float64]
    modality: Modality
    origin: DataOrigin
    sample_ids: tuple[str, ...] = ()
    feature_names: tuple[str, ...] | None = None
    space: str = "unspecified"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __init__(
        self,
        values: ArrayLike,
        *,
        modality: Modality,
        origin: DataOrigin,
        sample_ids: Sequence[str] | None = None,
        feature_names: Sequence[str] | None = None,
        space: str = "unspecified",
        metadata: dict[str, Any] | None = None,
    ) -> None:
        arr = np.array(values, dtype=np.float64, copy=True)
        if arr.ndim != 2:
            raise ValueError(f"values must be 2-D, got shape {arr.shape}")
        if not np.all(np.isfinite(arr)):
            raise ValueError("values contain NaN or inf; impute explicitly first")
        arr.setflags(write=False)
        n, d = arr.shape
        ids = tuple(
            str(i) for i in (sample_ids if sample_ids is not None else range(n))
        )
        if len(ids) != n:
            raise ValueError(f"{len(ids)} sample_ids for {n} rows")
        if len(set(ids)) != n:
            raise ValueError("sample_ids must be unique")
        names = tuple(feature_names) if feature_names is not None else None
        if names is not None and len(names) != d:
            raise ValueError(f"{len(names)} feature_names for {d} columns")
        object.__setattr__(self, "values", arr)
        object.__setattr__(self, "modality", Modality(modality))
        object.__setattr__(self, "origin", DataOrigin(origin))
        object.__setattr__(self, "sample_ids", ids)
        object.__setattr__(self, "feature_names", names)
        object.__setattr__(self, "space", space)
        object.__setattr__(self, "metadata", dict(metadata or {}))

    # ----------------------------------------------------------- properties
    @property
    def n_samples(self) -> int:
        return int(self.values.shape[0])

    @property
    def n_features(self) -> int:
        return int(self.values.shape[1])

    # ------------------------------------------------------------- methods
    def select(self, ids: Sequence[str]) -> SensoryRepresentation:
        """Return the rows for ``ids`` in the given order."""
        index = {s: i for i, s in enumerate(self.sample_ids)}
        missing = [s for s in ids if s not in index]
        if missing:
            raise KeyError(f"unknown sample_ids: {missing[:5]}")
        rows = [index[s] for s in ids]
        return self._replace(self.values[rows], sample_ids=list(ids))

    def with_values(
        self, values: ArrayLike, *, origin: DataOrigin, space: str | None = None
    ) -> SensoryRepresentation:
        """Same samples, new values (e.g. after projection). Origin is explicit."""
        return self._replace(values, origin=origin, space=space or self.space)

    def _replace(self, values: ArrayLike, **kw: Any) -> SensoryRepresentation:
        arr = np.asarray(values)
        names = (
            self.feature_names
            if arr.ndim == 2 and arr.shape[1] == self.n_features
            else None
        )
        params: dict[str, Any] = {
            "modality": self.modality,
            "origin": self.origin,
            "sample_ids": self.sample_ids,
            "feature_names": names,
            "space": self.space,
            "metadata": self.metadata,
        }
        params.update(kw)
        return SensoryRepresentation(values, **params)


def concatenate(
    reps: Sequence[SensoryRepresentation], *, allow_mixed_origin: bool = False
) -> SensoryRepresentation:
    """Stack representations row-wise.

    Raises unless all inputs share modality, space and feature dimension, and
    unless all share origin (or ``allow_mixed_origin=True``, in which case
    the result is labelled ``DERIVED`` only if all inputs were measured or
    derived, otherwise the *least* trustworthy origin is propagated).
    """
    if not reps:
        raise ValueError("nothing to concatenate")
    first = reps[0]
    for r in reps[1:]:
        if r.modality != first.modality or r.space != first.space:
            raise ValueError("cannot concatenate different modalities or spaces")
        if r.n_features != first.n_features:
            raise ValueError("feature dimension mismatch")
    origins = {r.origin for r in reps}
    if len(origins) > 1 and not allow_mixed_origin:
        raise ValueError(
            f"refusing to mix origins {sorted(o.value for o in origins)}; "
            "pass allow_mixed_origin=True if this is intended"
        )
    if DataOrigin.SYNTHETIC in origins:
        origin = DataOrigin.SYNTHETIC
    elif DataOrigin.PREDICTED in origins:
        origin = DataOrigin.PREDICTED
    elif len(origins) == 1:
        origin = first.origin
    else:
        origin = DataOrigin.DERIVED
    ids = [s for r in reps for s in r.sample_ids]
    return SensoryRepresentation(
        np.vstack([r.values for r in reps]),
        modality=first.modality,
        origin=origin,
        sample_ids=ids,
        feature_names=first.feature_names,
        space=first.space,
    )


def hstack(
    reps: Sequence[SensoryRepresentation], *, space: str | None = None
) -> SensoryRepresentation:
    """Join representations of the *same samples* column-wise.

    All inputs must have identical ``sample_ids`` in the same order and the
    same modality. Feature names are prefixed with each input's ``space`` so
    columns stay traceable. Origin follows the same rule as
    :func:`concatenate`: synthetic or predicted inputs taint the result, and
    mixing measured with derived inputs yields ``DERIVED``.
    """
    if len(reps) < 2:
        raise ValueError("hstack needs at least two representations")
    first = reps[0]
    for r in reps[1:]:
        if r.sample_ids != first.sample_ids:
            raise ValueError("hstack requires identical sample_ids in the same order")
        if r.modality != first.modality:
            raise ValueError("hstack requires a single modality")
    origins = {r.origin for r in reps}
    if DataOrigin.SYNTHETIC in origins:
        origin = DataOrigin.SYNTHETIC
    elif DataOrigin.PREDICTED in origins:
        origin = DataOrigin.PREDICTED
    elif len(origins) == 1:
        origin = first.origin
    else:
        origin = DataOrigin.DERIVED
    names: list[str] = []
    for r in reps:
        cols = r.feature_names or tuple(str(j) for j in range(r.n_features))
        names.extend(f"{r.space}:{c}" for c in cols)
    return SensoryRepresentation(
        np.hstack([r.values for r in reps]),
        modality=first.modality,
        origin=origin,
        sample_ids=first.sample_ids,
        feature_names=names,
        space=space or "+".join(r.space for r in reps),
        metadata={"parts": {r.space: r.n_features for r in reps}},
    )
