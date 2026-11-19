"""Keller & Vosshall (2016) olfactory psychophysics, doi:10.1186/s12868-016-0287-2.

Source file: ``12868_2016_287_MOESM1_ESM.xlsx`` (Additional file 1; data CC0).
Design: 480 molecules x 2 dilutions, plus 20 molecules repeated at both
dilutions (1000 stimuli), rated by 55 subjects.

Preprocessing choices are documented in
``configs/experiments/olfactory_baseline.yaml`` (amendment A1) and in
``datasets/provenance/audits/keller2016.md``.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SCALES: tuple[str, ...] = ("INTENSITY", "PLEASANTNESS", "FAMILIARITY")
DESCRIPTORS: tuple[str, ...] = (
    "EDIBLE", "BAKERY", "SWEET", "FRUIT", "FISH", "GARLIC", "SPICES", "COLD",
    "SOUR", "BURNT", "ACID", "WARM", "MUSKY", "SWEATY", "AMMONIA/URINOUS",
    "DECAYED", "WOOD", "GRASS", "FLOWER", "CHEMICAL",
)  # fmt: skip
TARGETS: tuple[str, ...] = SCALES + DESCRIPTORS

# Two source rows carry a CAS number in the CID column. Resolved by compound
# name via PubChem on 2026-11-19 (the first CAS is itself a typo for 110-19-0).
CID_CORRECTIONS: dict[str, int] = {
    "109-19-0": 8038,  # isobutyl acetate
    "3796-70-1": 1549778,  # geranylacetone
}

_SOURCE_COLUMNS: dict[str, str] = {
    "C.A.S.": "cas",
    "CID": "cid",
    "Odor": "odor",
    "Odor dilution": "dilution",
    "Subject # (this study)": "subject",
    "CAN OR CAN'T SMELL": "detection",
    "HOW STRONG IS THE SMELL?": "INTENSITY",
    "HOW PLEASANT IS THE SMELL?": "PLEASANTNESS",
    "HOW FAMILIAR IS THE SMELL?": "FAMILIARITY",
    **{d: d for d in DESCRIPTORS},
}
DETECTED = "I smell something"


def read_raw(path: str | Path) -> pd.DataFrame:
    """Read only the columns needed for perceptual modelling.

    Free-text odour descriptions and demographic columns are not loaded.
    """
    header = pd.read_excel(path, skiprows=2, nrows=0)
    by_clean = {str(c).strip(): c for c in header.columns}
    missing = [c for c in _SOURCE_COLUMNS if c not in by_clean]
    if missing:
        raise ValueError(f"unexpected source layout; missing columns: {missing}")
    raw = pd.read_excel(
        path, skiprows=2, usecols=[by_clean[c] for c in _SOURCE_COLUMNS]
    )
    raw.columns = [str(c).strip() for c in raw.columns]
    return raw


def _parse_dilution(text: object) -> float:
    num, den = str(text).replace(",", "").split("/")
    return float(num) / float(den)


def tidy(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalise a raw frame (source column names) into analysis columns.

    Returns one row per (subject, stimulus) with columns ``cid`` (int),
    ``dilution`` (float), ``replicate`` (bool), ``subject``, ``detected``
    (bool) and the 23 targets. Descriptors are 0 when a detecting subject did
    not apply them and NaN when the subject detected nothing.
    """
    df = raw.rename(columns=_SOURCE_COLUMNS)[list(_SOURCE_COLUMNS.values())].copy()
    cid = pd.to_numeric(df["cid"], errors="coerce")
    bad = cid.isna()
    cid[bad] = df.loc[bad, "cas"].map(CID_CORRECTIONS)
    if cid.isna().any():
        unresolved = sorted(df.loc[cid.isna(), "cas"].astype(str).unique())
        raise ValueError(f"unresolved CIDs for CAS {unresolved}")
    out = pd.DataFrame(
        {
            "cid": cid.astype(np.int64),
            "dilution": df["dilution"].map(_parse_dilution),
            "replicate": df["odor"]
            .astype(str)
            .str.contains("(replicate)", regex=False),
            "subject": df["subject"].astype(np.int64),
            "detected": df["detection"].astype(str).str.strip() == DETECTED,
        }
    )
    for s in SCALES:
        out[s] = pd.to_numeric(df[s], errors="coerce").where(out["detected"])
    for d in DESCRIPTORS:
        vals = pd.to_numeric(df[d], errors="coerce")
        out[d] = vals.fillna(0.0).where(out["detected"])
    return out


def population_targets(
    ratings: pd.DataFrame,
    *,
    concentration: str = "high",
    exclude_replicates: bool = True,
) -> pd.DataFrame:
    """Population-mean ratings per molecule at one concentration.

    Index: CID (int). Columns: the 23 targets plus ``dilution`` and
    ``n_detected``. Molecules that no subject detected are dropped.
    """
    if concentration not in {"high", "low"}:
        raise ValueError("concentration must be 'high' or 'low'")
    df = ratings[~ratings["replicate"]] if exclude_replicates else ratings
    pick = df.groupby("cid")["dilution"].transform(
        "max" if concentration == "high" else "min"
    )
    df = df[np.isclose(df["dilution"], pick)]
    grouped = df.groupby("cid")
    means = grouped[list(TARGETS)].mean()
    means["dilution"] = grouped["dilution"].first()
    means["n_detected"] = grouped["detected"].sum().astype(np.int64)
    return means[means["n_detected"] > 0].dropna(subset=list(TARGETS))


def replicate_reliability(ratings: pd.DataFrame) -> pd.DataFrame:
    """Test-retest reliability of population means from replicate stimuli.

    For every (CID, dilution) presented twice, compare the population mean of
    the original and the replicate presentation, and correlate them across
    pairs for each target. Returns columns ``pearson_r`` and ``n_pairs``.
    """
    rep_keys = ratings.loc[ratings["replicate"], ["cid", "dilution"]].drop_duplicates()
    sub = ratings.merge(rep_keys, on=["cid", "dilution"])
    means = sub.groupby(["cid", "dilution", "replicate"])[list(TARGETS)].mean()
    orig = means.xs(False, level="replicate")
    rep = means.xs(True, level="replicate").reindex(orig.index)
    rows = []
    for t in TARGETS:
        ok = orig[t].notna() & rep[t].notna()
        a, b = orig.loc[ok, t], rep.loc[ok, t]
        r = float(np.corrcoef(a, b)[0, 1]) if ok.sum() > 2 and a.std() > 0 else np.nan
        rows.append({"target": t, "pearson_r": r, "n_pairs": int(ok.sum())})
    return pd.DataFrame(rows).set_index("target")
