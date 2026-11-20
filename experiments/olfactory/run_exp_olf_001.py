"""EXP-OLF-001: molecular -> perceptual baseline on Keller & Vosshall (2016).

Usage (from the repository root):
    python experiments/olfactory/run_exp_olf_001.py [--config PATH] [--n-boot N]

Requires the ``chem`` and ``data`` extras and the audited raw file pinned in
the manifest. Writes results/exp-olf-001/ next to this script.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from numpy.typing import NDArray

from noetica.data import keller2016, pubchem
from noetica.decoders import MeanBaseline, RidgeDecoder
from noetica.encoders import Encoder, MorganFingerprintEncoder, RDKitDescriptorEncoder
from noetica.experiments.crossval import CVResult, evaluate, out_of_fold
from noetica.provenance import DataOrigin, DatasetManifest, Modality, verify_files
from noetica.representations import SensoryRepresentation, hstack
from noetica.reproducibility import RunRecord, set_global_seed

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = "experiments/olfactory/results/exp-olf-001"


def _fmt(t: tuple[float, float, float], digits: int = 3) -> str:
    est, lo, hi = t
    if math.isnan(est):
        return "n/a"
    return f"{est:.{digits}f} [{lo:.{digits}f}, {hi:.{digits}f}]"


def _encode(
    enc: dict[str, Any], smiles: list[str], ids: list[str]
) -> SensoryRepresentation:
    """Build the input representation named in the config's ``encoder`` block."""
    if enc["name"] == "combined":
        parts = [_encode(p, smiles, ids) for p in enc["parts"]]
        joined = hstack(parts)
        joined.metadata["dropped"] = [
            d for p in parts for d in p.metadata.get("dropped", [])
        ]
        return joined
    encoder: Encoder[str]
    if enc["name"] == "morgan":
        encoder = MorganFingerprintEncoder(radius=enc["radius"], n_bits=enc["n_bits"])
    elif enc["name"] == "rdkit-descriptors":
        encoder = RDKitDescriptorEncoder(transform=enc.get("transform"))
    else:
        raise ValueError(f"unknown encoder {enc['name']!r}")
    return encoder.transform(smiles, ids=ids)


@dataclass
class Pipeline:
    """Everything a run computes before anything is written to disk."""

    X: SensoryRepresentation
    Y: SensoryRepresentation
    oof: dict[str, NDArray[np.float64]]
    results: dict[str, CVResult]
    ceiling: pd.DataFrame
    ridge_grid: tuple[float, ...]
    cache: Path


def run_pipeline(cfg: dict[str, Any], n_boot: int) -> Pipeline:
    """Provenance gate, targets, encoding and grouped cross-validation.

    Deterministic given ``cfg``: reused by analyses that need the
    out-of-fold predictions of an earlier experiment.
    """
    seed = int(cfg["seed"])
    set_global_seed(seed)
    boot = cfg["evaluation"]["bootstrap"]
    # 1. Provenance gate --------------------------------------------------
    manifest = DatasetManifest.from_yaml(ROOT / cfg["data"]["manifest"])
    errors = manifest.validate()
    if manifest.audit_status != "approved":
        errors.append(f"manifest audit_status is {manifest.audit_status!r}")
    errors += verify_files(manifest, ROOT / cfg["data"]["raw_root"])
    if errors:
        raise SystemExit("provenance check failed:\n  " + "\n  ".join(errors))
    raw_path = ROOT / cfg["data"]["raw_root"] / manifest.files[0].path

    # 2. Targets ----------------------------------------------------------
    ratings = keller2016.tidy(keller2016.read_raw(raw_path))
    targets = keller2016.population_targets(
        ratings,
        concentration=cfg["data"]["concentration"],
        exclude_replicates=cfg["data"]["exclude_replicates"],
    )
    ceiling = keller2016.replicate_reliability(ratings)

    # 3. Inputs -----------------------------------------------------------
    cache = ROOT / "datasets/processed/keller2016/cid_smiles.csv"
    smiles = pubchem.smiles_for(targets.index, cache)
    ids = [str(c) for c in targets.index]
    enc = cfg["encoder"]
    X = _encode(enc, [smiles[c] for c in targets.index], ids)
    Y = SensoryRepresentation(
        targets[list(keller2016.TARGETS)].to_numpy(),
        modality=Modality.OLFACTORY,
        origin=DataOrigin.DERIVED,  # population means of measured ratings
        sample_ids=ids,
        feature_names=keller2016.TARGETS,
        space="keller2016-population-mean",
    )

    # 4. Models -----------------------------------------------------------
    factories: dict[str, Any] = {}
    ridge_grid: tuple[float, ...] = ()
    for m in cfg["models"]:
        if m["name"] == "mean-baseline":
            factories[m["name"]] = MeanBaseline
        elif m["name"] == "ridge":
            if "alphas_logspace" in m:
                ls = m["alphas_logspace"]
                alphas = tuple(
                    float(a)
                    for a in np.logspace(ls["start"], ls["stop"], int(ls["num"]))
                )
            else:
                alphas = tuple(float(a) for a in m["alphas"])
            ridge_grid = alphas
            pta = bool(m.get("alpha_per_target", False))
            factories[m["name"]] = lambda a=alphas, p=pta: RidgeDecoder(
                alphas=a, alpha_per_target=p
            )
        else:
            raise ValueError(f"unknown model {m['name']!r}")

    results: dict[str, CVResult] = {}
    oofs: dict[str, NDArray[np.float64]] = {}
    for name, make in factories.items():
        oof, alphas = out_of_fold(
            make, X, Y, n_splits=cfg["split"]["n_splits"], seed=seed
        )
        results[name] = evaluate(
            name,
            oof,
            Y,
            keller2016.TARGETS,
            n_boot=n_boot,
            alpha=float(boot["alpha"]),
            seed=seed,
            fold_alphas=alphas,
            correlations=not isinstance(make(), MeanBaseline),
        )
        oofs[name] = oof
    return Pipeline(X, Y, oofs, results, ceiling, ridge_grid, cache)


def summary_metrics(p: Pipeline) -> dict[str, float]:
    """The metrics dictionary stored in ``run_record.json``."""
    metrics: dict[str, float] = {"n_molecules": float(p.Y.n_samples)}
    for name, r in p.results.items():
        for label, triple in (("mean_r", r.mean_r), ("mse", r.mse)):
            for suffix, v in zip(("", "_ci_low", "_ci_high"), triple, strict=True):
                metrics[f"{name}_{label}{suffix}"] = float(v)
    metrics["retest_mean_r"] = float(p.ceiling["pearson_r"].mean())
    return metrics


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--config",
        type=Path,
        default=ROOT / "configs/experiments/olfactory_baseline.yaml",
    )
    ap.add_argument("--n-boot", type=int, default=None, help="override for smoke tests")
    ap.add_argument(
        "--out", type=Path, default=None, help="override output dir (verification)"
    )
    args = ap.parse_args()

    cfg: dict[str, Any] = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed = int(cfg["seed"])
    n_boot = args.n_boot or int(cfg["evaluation"]["bootstrap"]["n_boot"])
    out_dir = args.out or ROOT / cfg.get("output", DEFAULT_OUT)
    title = cfg.get("id", "EXP-OLF-001")
    # Captured before any output is written, so git state reflects the code run.
    record = RunRecord(
        experiment=cfg["experiment"], seed=seed, config={**cfg, "n_boot_used": n_boot}
    )
    if record.git_dirty:
        print("WARNING: uncommitted changes - this run is not tied to a commit")

    p = run_pipeline(cfg, n_boot)
    X, Y, results, ceiling, ridge_grid, cache = (
        p.X,
        p.Y,
        p.results,
        p.ceiling,
        p.ridge_grid,
        p.cache,
    )

    # 5. Record -----------------------------------------------------------
    out_dir.mkdir(parents=True, exist_ok=True)
    ridge = results["ridge"]
    fa = np.asarray(ridge.fold_alphas)  # [fold, target]
    shared = bool(np.all(fa == fa[:, :1]))
    lo_edge, hi_edge = min(ridge_grid), max(ridge_grid)
    per_target = pd.DataFrame(
        {
            "ridge_r": {t: v[0] for t, v in ridge.per_target_r.items()},
            "ridge_r_ci_low": {t: v[1] for t, v in ridge.per_target_r.items()},
            "ridge_r_ci_high": {t: v[2] for t, v in ridge.per_target_r.items()},
        }
    ).join(ceiling.rename(columns={"pearson_r": "retest_r", "n_pairs": "retest_pairs"}))
    if not shared:
        per_target["ridge_alpha_median"] = pd.Series(
            np.median(fa, axis=0), index=list(keller2016.TARGETS)
        )
        per_target["ridge_alpha_min"] = pd.Series(
            fa.min(axis=0), index=list(keller2016.TARGETS)
        )
        per_target["ridge_alpha_max"] = pd.Series(
            fa.max(axis=0), index=list(keller2016.TARGETS)
        )
    per_target.index.name = "target"
    per_target.loc[list(keller2016.TARGETS)].to_csv(
        out_dir / "per_target.csv", float_format="%.4f"
    )

    metrics = summary_metrics(p)

    record.metrics = metrics
    record.notes = (
        f"manifest sha256 verified; smiles cache {cache.relative_to(ROOT)}; "
        f"ridge fold alphas {fa[:, 0].tolist() if shared else fa.tolist()}"
    )
    record.save(out_dir / "run_record.json")

    lines = [
        f"# {title} results",
        "",
        "*Generated by `run_exp_olf_001.py`; do not edit by hand.*",
        "",
        f"- Run: `{record.started_at}` · commit `{record.git_commit}` · "
        f"config hash `{record.config_hash}` · seed {seed} · bootstrap n={n_boot}",
        f"- Uncommitted changes at run time: {'YES' if record.git_dirty else 'no'}",
        f"- Molecules: {Y.n_samples} (high concentration, replicates excluded); "
        f"targets: {Y.n_features}",
        f"- Input: `{X.space}`, {X.n_features} features"
        + (
            f" ({len(X.metadata['dropped'])} dropped as non-finite: "
            f"{', '.join(X.metadata['dropped'])})"
            if X.metadata.get("dropped")
            else ""
        ),
        f"- Ridge alpha grid: {lo_edge:g} … {hi_edge:g} ({len(ridge_grid)} values); "
        + (
            f"chosen per fold: {fa[:, 0].tolist()}"
            + (" — **at grid edge**" if fa.max() >= hi_edge else "")
            if shared
            else "chosen per target and fold; targets with an edge alpha in any "
            f"fold: {int(((fa <= lo_edge) | (fa >= hi_edge)).any(axis=0).sum())}"
            f"/{fa.shape[1]}"
        ),
        "",
        "| Model | Mean Pearson r across targets [95% CI] | MSE [95% CI] |",
        "| --- | --- | --- |",
    ]
    for name, r in results.items():
        lines.append(f"| {name} | {_fmt(r.mean_r)} | {_fmt(r.mse, 1)} |")
    lines += [
        "",
        f"Test-retest noise ceiling (mean across targets): "
        f"r = {ceiling['pearson_r'].mean():.3f} "
        f"(from {int(ceiling['n_pairs'].max())} replicate stimulus pairs, "
        "both concentrations)",
        "",
        "| Target | Ridge r [95% CI] | Test-retest r |"
        + ("" if shared else " Ridge alpha median (min-max over folds) |"),
        "| --- | --- | --- |" + ("" if shared else " --- |"),
    ]
    for j, t in enumerate(keller2016.TARGETS):
        alpha_cell = (
            ""
            if shared
            else f" {np.median(fa[:, j]):g} ({fa[:, j].min():g}-{fa[:, j].max():g}) |"
        )
        lines.append(
            f"| {t} | {_fmt(ridge.per_target_r[t])} "
            f"| {ceiling.loc[t, 'pearson_r']:.3f} |" + alpha_cell
        )
    (out_dir / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(json.dumps({k: round(v, 4) for k, v in metrics.items()}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
