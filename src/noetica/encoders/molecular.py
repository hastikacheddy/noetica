"""Molecular structure encoders (requires the optional ``chem`` extra: RDKit)."""

from __future__ import annotations

import importlib
from collections.abc import Sequence
from typing import Any

import numpy as np

from noetica.encoders.base import Encoder
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation


def _require_rdkit() -> tuple[Any, Any]:
    """Import RDKit lazily and dynamically.

    The dynamic import keeps RDKit optional and stops mypy from loading
    RDKit's bundled stubs, which do not parse under current mypy releases.
    """
    try:
        chem = importlib.import_module("rdkit.Chem")
        fpgen = importlib.import_module("rdkit.Chem.rdFingerprintGenerator")
    except ImportError as exc:  # pragma: no cover - exercised only without rdkit
        raise ImportError(
            "RDKit is required for molecular encoders: pip install 'noetica[chem]'"
        ) from exc
    return chem, fpgen


class MorganFingerprintEncoder(Encoder[str]):
    """Binary Morgan (ECFP-like) fingerprints from SMILES strings.

    A standard, parameter-free structural baseline for molecular-to-perceptual
    prediction. The output is a deterministic function of the input structure
    and is therefore labelled ``DERIVED``, not ``MEASURED``.
    """

    def __init__(self, radius: int = 2, n_bits: int = 2048) -> None:
        if radius < 0 or n_bits <= 0:
            raise ValueError("radius must be >= 0 and n_bits > 0")
        self.radius = radius
        self.n_bits = n_bits
        self.space = f"morgan-r{radius}-{n_bits}"

    def transform(
        self, stimuli: Sequence[str], ids: Sequence[str] | None = None
    ) -> SensoryRepresentation:
        chem, fpgen = _require_rdkit()
        gen = fpgen.GetMorganGenerator(radius=self.radius, fpSize=self.n_bits)
        rows = np.zeros((len(stimuli), self.n_bits), dtype=np.float64)
        for i, smi in enumerate(stimuli):
            mol = chem.MolFromSmiles(smi)
            if mol is None:
                raise ValueError(f"invalid SMILES at index {i}: {smi!r}")
            rows[i] = gen.GetFingerprintAsNumPy(mol)
        return SensoryRepresentation(
            rows,
            modality=Modality.MOLECULAR,
            origin=DataOrigin.DERIVED,
            sample_ids=ids if ids is not None else list(stimuli),
            space=self.space,
        )
