from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from noetica.provenance import DataOrigin
from noetica.reproducibility import RunRecord, config_hash, set_global_seed


def test_seed_reproducible() -> None:
    a = set_global_seed(42).normal(size=5)
    b = set_global_seed(42).normal(size=5)
    np.testing.assert_array_equal(a, b)
    with pytest.raises(ValueError):
        set_global_seed(-1)


def test_config_hash_order_invariant() -> None:
    assert config_hash({"a": 1, "b": [1, 2]}) == config_hash({"b": [1, 2], "a": 1})
    assert config_hash({"a": 1}) != config_hash({"a": 2})


def test_run_record_saves(tmp_path: Path) -> None:
    rec = RunRecord(experiment="unit", seed=0, config={"x": 1})
    out = json.loads(rec.save(tmp_path / "run.json").read_text())
    assert out["config_hash"] == config_hash({"x": 1})
    assert "numpy" in out["packages"]


def test_morgan_encoder() -> None:
    pytest.importorskip("rdkit")
    from noetica.encoders import MorganFingerprintEncoder

    rep = MorganFingerprintEncoder(n_bits=256).transform(
        ["CCO", "c1ccccc1"], ids=["ethanol", "benzene"]
    )
    assert rep.values.shape == (2, 256)
    assert rep.origin is DataOrigin.DERIVED
    with pytest.raises(ValueError):
        MorganFingerprintEncoder().transform(["not-a-smiles(("])


def test_run_record_tracks_git_state() -> None:
    rec = RunRecord(experiment="unit", seed=0, config={})
    if rec.git_commit is None:
        assert rec.git_dirty is None
    else:
        assert isinstance(rec.git_dirty, bool)


def test_rdkit_descriptor_encoder() -> None:
    pytest.importorskip("rdkit")
    from noetica.encoders import RDKitDescriptorEncoder

    smiles = ["CCO", "c1ccccc1", "CC(=O)OCC(C)C", "O"]  # water stresses BCUT2D
    rep = RDKitDescriptorEncoder().transform(smiles, ids=["a", "b", "c", "d"])
    raw = RDKitDescriptorEncoder(transform=None).transform(smiles)
    assert rep.origin is DataOrigin.DERIVED
    assert rep.feature_names is not None and len(rep.feature_names) == rep.n_features
    assert np.isfinite(rep.values).all()
    assert rep.metadata["dropped"] == raw.metadata["dropped"]
    np.testing.assert_allclose(
        rep.values, np.sign(raw.values) * np.log1p(np.abs(raw.values))
    )
    with pytest.raises(ValueError):
        RDKitDescriptorEncoder(transform="zscore")
