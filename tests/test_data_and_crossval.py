"""Loader, PubChem parsing and cross-validation tests on SYNTHETIC inputs.

The real Keller (2016) file is never needed in CI.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from noetica.data import keller2016 as k
from noetica.data import pubchem
from noetica.decoders import MeanBaseline, RidgeDecoder
from noetica.experiments.crossval import evaluate, out_of_fold
from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation


def _raw_rows() -> pd.DataFrame:
    """Two molecules x two dilutions x two subjects, plus one replicate pair."""
    rows = []
    stimuli = [
        ("64-17-5", 702, "ethanol", "1/10"),
        ("64-17-5", 702, "ethanol", "1/1,000"),
        ("109-19-0", "109-19-0", "isobutyl acetate", "1/1,000"),  # CAS-in-CID error
        ("109-19-0", "109-19-0", "isobutyl acetate", "1/100,000"),
        ("64-17-5", 702, "ethanol (replicate)", "1/10"),
    ]
    for cas, cid, odor, dil in stimuli:
        for subj, detected in ((1, True), (2, odor != "isobutyl acetate")):
            row = {
                "C.A.S.": cas,
                "CID": cid,
                "Odor": odor,
                "Odor dilution": dil,
                "Subject # (this study)": subj,
                "CAN OR CAN'T SMELL": "I smell something"
                if detected
                else "I can't smell anything",
                "HOW STRONG IS THE SMELL?": 50.0 + subj if detected else np.nan,
                "HOW PLEASANT IS THE SMELL?": 40.0 if detected else np.nan,
                "HOW FAMILIAR IS THE SMELL?": 30.0 if detected else np.nan,
            }
            for d in k.DESCRIPTORS:
                row[d] = 80.0 if (detected and d == "SWEET") else np.nan
            rows.append(row)
    df = pd.DataFrame(rows)
    return df


def test_tidy_fixes_cid_and_semantics() -> None:
    t = k.tidy(_raw_rows())
    assert set(t["cid"]) == {702, 8038}
    assert t["replicate"].sum() == 2
    assert set(t["dilution"]) == {0.1, 0.001, 0.00001}
    undetected = t[~t["detected"]]
    assert undetected[list(k.TARGETS)].isna().all().all()
    detected = t[t["detected"]]
    assert (detected["SWEET"] == 80.0).all()
    assert (detected["FISH"] == 0.0).all()  # unapplied descriptor -> 0


def test_tidy_rejects_unknown_cid() -> None:
    raw = _raw_rows()
    raw.loc[0, ["CID", "C.A.S."]] = "not-a-cid"
    with pytest.raises(ValueError, match="unresolved"):
        k.tidy(raw)


def test_population_targets_high_concentration() -> None:
    targets = k.population_targets(k.tidy(_raw_rows()))
    assert targets.loc[702, "dilution"] == pytest.approx(0.1)
    assert targets.loc[8038, "dilution"] == pytest.approx(0.001)
    assert targets.loc[702, "INTENSITY"] == pytest.approx(51.5)  # mean of 51, 52
    assert targets.loc[8038, "n_detected"] == 1
    assert not targets[list(k.TARGETS)].isna().any().any()


def test_replicate_reliability_shape() -> None:
    rel = k.replicate_reliability(k.tidy(_raw_rows()))
    assert list(rel.index) == list(k.TARGETS)
    assert (rel["n_pairs"] == 1).all()  # too few pairs -> r is NaN, never invented
    assert rel["pearson_r"].isna().all()


def test_pubchem_parse_both_property_generations(tmp_path: Path) -> None:
    new = {"PropertyTable": {"Properties": [{"CID": 1, "SMILES": "C"}]}}
    old = {"PropertyTable": {"Properties": [{"CID": 2, "IsomericSMILES": "CC"}]}}
    assert pubchem.parse_properties(new) == {1: "C"}
    assert pubchem.parse_properties(old) == {2: "CC"}
    cache = tmp_path / "smiles.csv"
    pubchem.write_cache(cache, {1: "C", 2: "CC"})
    assert pubchem.read_cache(cache) == {1: "C", 2: "CC"}
    assert pubchem.smiles_for([2, 1], cache) == {1: "C", 2: "CC"}  # no network


def test_out_of_fold_and_evaluate(rng: np.random.Generator) -> None:
    n = 60
    ids = [f"m{i}" for i in range(n)]
    X = rng.normal(size=(n, 8))
    Y = X[:, :2] @ np.array([[1.0, 0.5], [0.2, -1.0]]) + 0.1 * rng.normal(size=(n, 2))
    xr = SensoryRepresentation(
        X, modality=Modality.MOLECULAR, origin=DataOrigin.SYNTHETIC, sample_ids=ids
    )
    yr = SensoryRepresentation(
        Y, modality=Modality.OLFACTORY, origin=DataOrigin.SYNTHETIC, sample_ids=ids
    )
    oof, alphas = out_of_fold(RidgeDecoder, xr, yr, n_splits=5, seed=0)
    oof2, _ = out_of_fold(RidgeDecoder, xr, yr, n_splits=5, seed=0)
    np.testing.assert_array_equal(oof, oof2)
    assert len(alphas) == 5
    res = evaluate("ridge", oof, yr, ["a", "b"], n_boot=100, alpha=0.05, seed=0)
    assert res.mean_r[0] > 0.9
    assert set(res.per_target_r) == {"a", "b"}

    base_oof, _ = out_of_fold(MeanBaseline, xr, yr, n_splits=5, seed=0)
    base = evaluate(
        "mean", base_oof, yr, ["a", "b"], n_boot=100, alpha=0.05, seed=0,
        correlations=False,
    )  # fmt: skip
    assert np.isnan(base.mean_r[0]) and base.per_target_r == {}
    assert base.mse[0] > res.mse[0]
