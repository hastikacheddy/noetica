"""ANA-OLF-001: paired bootstrap comparison of the EXP-OLF-001/002/003 inputs.

Usage (from the repository root):
    python experiments/olfactory/analysis_paired.py [--config PATH] [--out DIR]

Recomputes each experiment's out-of-fold predictions from its committed
config, refuses to continue unless the recomputed metrics exactly equal the
committed run records, then runs the declared paired bootstrap.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from numpy.typing import NDArray

from noetica.data import keller2016
from noetica.evaluation import mean_columnwise_correlation, mse, paired_bootstrap_diff
from noetica.reproducibility import RunRecord

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_exp_olf_001 as runner

ROOT = runner.ROOT


def _pearson(a: NDArray[np.float64], b: NDArray[np.float64]) -> float:
    a, b = a.ravel(), b.ravel()
    if np.ptp(a) == 0 or np.ptp(b) == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def _same(a: dict[str, float], b: dict[str, float]) -> bool:
    if a.keys() != b.keys():
        return False
    return all(a[k] == b[k] or (math.isnan(a[k]) and math.isnan(b[k])) for k in a)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--config", type=Path, default=ROOT / "configs/analyses/ana_olf_001_paired.yaml"
    )
    ap.add_argument("--out", type=Path, default=None, help="override output dir")
    args = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):  # Windows consoles default to cp1252
        sys.stdout.reconfigure(encoding="utf-8")

    cfg: dict[str, Any] = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    seed, n_boot = int(cfg["seed"]), int(cfg["n_boot"])
    out_dir = args.out or ROOT / cfg["output"]
    record = RunRecord(experiment=cfg["experiment"], seed=seed, config=cfg)
    if record.git_dirty:
        print("WARNING: uncommitted changes - this run is not tied to a commit")

    # 1. Recompute and verify each experiment -----------------------------
    preds: dict[str, NDArray[np.float64]] = {}
    y_ref: NDArray[np.float64] | None = None
    ids_ref: tuple[str, ...] | None = None
    sources: dict[str, str] = {}
    for name, spec in cfg["inputs"].items():
        ecfg = yaml.safe_load((ROOT / spec["config"]).read_text(encoding="utf-8"))
        p = runner.run_pipeline(ecfg, int(ecfg["evaluation"]["bootstrap"]["n_boot"]))
        committed = json.loads(
            (ROOT / spec["results"] / "run_record.json").read_text(encoding="utf-8")
        )
        if not _same(runner.summary_metrics(p), committed["metrics"]):
            raise SystemExit(
                f"ABORT: recomputed metrics for {name!r} differ from "
                f"{spec['results']}/run_record.json"
            )
        if y_ref is None:
            y_ref, ids_ref = p.Y.values, p.Y.sample_ids
        elif p.Y.sample_ids != ids_ref or not np.array_equal(p.Y.values, y_ref):
            raise SystemExit(f"ABORT: targets for {name!r} differ; pairing invalid")
        preds[name] = p.oof[cfg["model"]]
        sources[name] = f"{committed['experiment']} @ {committed['git_commit'][:7]}"
        print(f"verified {name}: metrics match committed run record", flush=True)
    assert y_ref is not None

    # 2. Paired bootstrap -------------------------------------------------
    k = len(cfg["pairs"])
    fam = float(cfg["family_alpha"])
    adj_key = f"{100 * (1 - fam / k):.4g}"
    rows: list[dict[str, Any]] = []
    for a, b in cfg["pairs"]:
        for metric_name, fn in (("mean_r", mean_columnwise_correlation), ("mse", mse)):
            res = paired_bootstrap_diff(
                fn, y_ref, preds[a], preds[b],
                n_boot=n_boot, alphas=(0.05, fam / k), seed=seed,
            )  # fmt: skip
            rows.append({"a": a, "b": b, "metric": metric_name, **res})
    paired = pd.DataFrame(rows)

    def verdict(r: pd.Series) -> str:
        lo, hi = r[f"ci{adj_key}_low"], r[f"ci{adj_key}_high"]
        better_is_higher = r["metric"] == "mean_r"
        if lo > 0:
            return f"{r['a']} {'better' if better_is_higher else 'worse'}"
        if hi < 0:
            return f"{r['a']} {'worse' if better_is_higher else 'better'}"
        return "not detected"

    paired["verdict"] = paired.apply(verdict, axis=1)

    per_rows: list[dict[str, Any]] = []
    for a, b in cfg["pairs"]:
        for j, t in enumerate(keller2016.TARGETS):
            res = paired_bootstrap_diff(
                _pearson, y_ref[:, j], preds[a][:, j], preds[b][:, j],
                n_boot=n_boot, alphas=(0.05,), seed=seed,
            )  # fmt: skip
            per_rows.append({"a": a, "b": b, "target": t, **res})
    per_target = pd.DataFrame(per_rows)

    # 3. Write --------------------------------------------------------------
    out_dir.mkdir(parents=True, exist_ok=True)
    paired.to_csv(out_dir / "paired.csv", index=False, float_format="%.4f")
    per_target.to_csv(
        out_dir / "per_target_paired.csv", index=False, float_format="%.4f"
    )
    prim = paired[paired["metric"] == "mean_r"]
    record.metrics = {
        f"{r.a}_minus_{r.b}_{r.metric}": float(r["diff"]) for _, r in paired.iterrows()
    }
    record.notes = "verified inputs: " + "; ".join(
        f"{k}={v}" for k, v in sources.items()
    )
    record.save(out_dir / "run_record.json")

    def ci(r: pd.Series, key: str, d: int) -> str:
        return f"[{r[f'ci{key}_low']:+.{d}f}, {r[f'ci{key}_high']:+.{d}f}]"

    lines = [
        f"# {cfg['id']} results",
        "",
        "*Generated by `analysis_paired.py`; do not edit by hand.*",
        "",
        f"- Run: `{record.started_at}` · commit `{record.git_commit}` · "
        f"config hash `{record.config_hash}` · seed {seed} · "
        f"bootstrap n={n_boot} (paired)",
        f"- Uncommitted changes at run time: {'YES' if record.git_dirty else 'no'}",
        "- Inputs re-computed and verified against committed run records: "
        + "; ".join(f"{k} = {v}" for k, v in sources.items()),
        f"- Decision rule: detected only if the Bonferroni-adjusted {adj_key}% CI "
        f"excludes 0 ({k} comparisons). Post-hoc analysis.",
        "",
        "## Primary: mean Pearson r across 23 targets",
        "",
        f"| Comparison (a - b) | Δ mean r | 95% CI | {adj_key}% CI (adjusted) "
        "| Share of replicates a <= b | Verdict |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in prim.iterrows():
        lines.append(
            f"| {r['a']} - {r['b']} | {r['diff']:+.3f} | {ci(r, '95', 3)} "
            f"| {ci(r, adj_key, 3)} | {r['frac_le_zero']:.3f} | {r['verdict']} |"
        )
    lines += [
        "",
        "## Secondary: MSE (lower is better)",
        "",
        f"| Comparison (a - b) | Δ MSE | 95% CI | {adj_key}% CI (adjusted) | Verdict |",
        "| --- | --- | --- | --- | --- |",
    ]
    for _, r in paired[paired["metric"] == "mse"].iterrows():
        lines.append(
            f"| {r['a']} - {r['b']} | {r['diff']:+.2f} | {ci(r, '95', 2)} "
            f"| {ci(r, adj_key, 2)} | {r['verdict']} |"
        )
    lines += [
        "",
        "## Exploratory: per-target Δ r (95% CI, no correction)",
        "",
        "| Target | " + " | ".join(f"{a} - {b}" for a, b in cfg["pairs"]) + " |",
        "| --- |" + " --- |" * k,
    ]
    for t in keller2016.TARGETS:
        cells = []
        for a, b in cfg["pairs"]:
            r = per_target[
                (per_target["a"] == a)
                & (per_target["b"] == b)
                & (per_target["target"] == t)
            ].iloc[0]
            mark = " *" if r["ci95_low"] > 0 or r["ci95_high"] < 0 else ""
            cells.append(f"{r['diff']:+.3f} {ci(r, '95', 3)}{mark}")
        lines.append(f"| {t} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "\\* 95% CI excludes 0 (uncorrected; 69 comparisons — expect ~3 by chance).",
    ]
    (out_dir / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
