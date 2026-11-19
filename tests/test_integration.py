"""End-to-end pipeline on SYNTHETIC data.

This exercises the plumbing (grouped split -> baseline + model -> bootstrap
metrics -> RunRecord). It says nothing about real olfactory perception.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from noetica.decoders import MeanBaseline, RidgeDecoder
from noetica.evaluation import (
    assert_disjoint,
    bootstrap_ci,
    group_train_test_split,
    mse,
)
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation
from noetica.reproducibility import RunRecord, set_global_seed


@pytest.mark.integration
def test_synthetic_molecule_to_percept_pipeline(tmp_path: Path) -> None:
    config = {"seed": 7, "n_molecules": 120, "n_features": 16, "n_targets": 4}
    rng = set_global_seed(config["seed"])
    ids = [f"cid{i}" for i in range(config["n_molecules"])]
    X = rng.normal(size=(config["n_molecules"], config["n_features"]))
    Y = np.tanh(X[:, :4]) + 0.2 * rng.normal(
        size=(config["n_molecules"], config["n_targets"])
    )
    xr = SensoryRepresentation(
        X, modality=Modality.MOLECULAR, origin=DataOrigin.SYNTHETIC, sample_ids=ids
    )
    yr = SensoryRepresentation(
        Y, modality=Modality.OLFACTORY, origin=DataOrigin.SYNTHETIC, sample_ids=ids
    )

    train, test = group_train_test_split(ids, seed=config["seed"])
    tr_ids = [ids[i] for i in train]
    te_ids = [ids[i] for i in test]
    assert_disjoint(tr_ids, te_ids)

    metrics: dict[str, float] = {}
    for model in (MeanBaseline(), RidgeDecoder()):
        pred = model.fit(xr.select(tr_ids), yr.select(tr_ids)).predict(
            xr.select(te_ids)
        )
        assert pred.origin is DataOrigin.PREDICTED
        est, lo, hi = bootstrap_ci(
            mse, yr.select(te_ids).values, pred.values, n_boot=200, seed=0
        )
        metrics[f"{model.name}_mse"] = est
        metrics[f"{model.name}_mse_ci_low"] = lo
        metrics[f"{model.name}_mse_ci_high"] = hi

    assert metrics["ridge_mse"] < metrics["mean-baseline_mse"]
    rec = RunRecord(
        experiment="synthetic-integration",
        seed=config["seed"],
        config=config,
        metrics=metrics,
    )
    assert rec.save(tmp_path / "run.json").exists()
