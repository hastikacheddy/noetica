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


class RDKitDescriptorEncoder(Encoder[str]):
    """RDKit's full 2-D molecular descriptor set from SMILES strings.

    Preprocessing is fixed in advance and never looks at targets:

    * descriptors that are non-finite for **any** molecule in the encoded batch
      are dropped (the dropped names are kept in ``metadata["dropped"]``).
      This uses only molecular structure, so it is label-free, but the column
      set depends on the batch: encode all molecules of a study together.
    * ``transform="signed_log1p"`` applies ``sign(x) * log1p(|x|)`` to every
      value. It is a fixed per-molecule map that tames heavy tails such as
      Ipc; scaling is left to the decoder, fitted on training folds only.

    The descriptor list depends on the RDKit version, which is recorded in
    ``space`` and ``metadata``.
    """

    def __init__(self, transform: str | None = "signed_log1p") -> None:
        if transform not in (None, "signed_log1p"):
            raise ValueError("transform must be None or 'signed_log1p'")
        self.transform_name = transform
        self.space = "rdkit-descriptors"

    def transform(
        self, stimuli: Sequence[str], ids: Sequence[str] | None = None
    ) -> SensoryRepresentation:
        chem, _ = _require_rdkit()
        rdkit = importlib.import_module("rdkit")
        descriptors = importlib.import_module("rdkit.Chem.Descriptors")
        rdlogger = importlib.import_module("rdkit.RDLogger")
        rdlogger.DisableLog("rdApp.*")
        try:
            names = [name for name, _ in descriptors.descList]
            rows = np.empty((len(stimuli), len(names)), dtype=np.float64)
            for i, smi in enumerate(stimuli):
                mol = chem.MolFromSmiles(smi)
                if mol is None:
                    raise ValueError(f"invalid SMILES at index {i}: {smi!r}")
                rows[i] = [float(fn(mol)) for _, fn in descriptors.descList]
        finally:
            rdlogger.EnableLog("rdApp.*")
        with np.errstate(invalid="ignore", over="ignore"):
            finite = np.asarray(np.isfinite(rows).all(axis=0), dtype=bool)
        kept = [n for n, ok in zip(names, finite.tolist(), strict=True) if ok]
        dropped = [n for n, ok in zip(names, finite.tolist(), strict=True) if not ok]
        values = rows[:, finite]
        if self.transform_name == "signed_log1p":
            values = np.sign(values) * np.log1p(np.abs(values))
        version = str(rdkit.__version__)
        self.space = f"rdkit-descriptors-{version}-{self.transform_name or 'raw'}"
        return SensoryRepresentation(
            values,
            modality=Modality.MOLECULAR,
            origin=DataOrigin.DERIVED,
            sample_ids=ids if ids is not None else list(stimuli),
            feature_names=kept,
            space=self.space,
            metadata={"rdkit_version": version, "dropped": dropped},
        )
