"""Seeds, configuration hashing and run records."""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import platform
import random
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

_TRACKED_PACKAGES = (
    "noetica",
    "numpy",
    "scipy",
    "pandas",
    "scikit-learn",
    "torch",
    "rdkit",
)


def set_global_seed(
    seed: int, *, deterministic_torch: bool = True
) -> np.random.Generator:
    """Seed Python, NumPy and (if installed) PyTorch; return a NumPy Generator.

    Prefer passing the returned generator explicitly over relying on global
    state.
    """
    if not 0 <= seed < 2**32:
        raise ValueError("seed must be in [0, 2**32)")
    random.seed(seed)
    np.random.seed(seed)  # noqa: NPY002 - legacy global state for third-party code
    os.environ["PYTHONHASHSEED"] = str(seed)  # affects subprocesses only
    try:
        import torch
    except ImportError:
        pass
    else:
        torch.manual_seed(seed)
        if deterministic_torch:
            torch.use_deterministic_algorithms(True, warn_only=True)
    return np.random.default_rng(seed)


def config_hash(config: dict[str, Any]) -> str:
    """Stable short hash of a JSON-serialisable configuration."""
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def _git(*args: str, cwd: Path | None = None) -> str | None:
    try:
        out = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout


def _git_commit(cwd: Path | None = None) -> str | None:
    out = _git("rev-parse", "HEAD", cwd=cwd)
    if out is None:
        return None
    return out.strip() or None


def _git_dirty(cwd: Path | None = None) -> bool | None:
    """True if tracked or untracked (non-ignored) files differ from HEAD."""
    out = _git("status", "--porcelain", cwd=cwd)
    return None if out is None else bool(out.strip())


def _package_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    for name in _TRACKED_PACKAGES:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            continue
    return versions


@dataclass
class RunRecord:
    """Everything needed to re-run, audit or cite an experiment run."""

    experiment: str
    seed: int
    config: dict[str, Any]
    config_hash: str = ""
    git_commit: str | None = None
    git_dirty: bool | None = None
    python: str = field(default_factory=lambda: sys.version.split()[0])
    platform: str = field(default_factory=platform.platform)
    packages: dict[str, str] = field(default_factory=_package_versions)
    started_at: str = field(
        default_factory=lambda: dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    )
    metrics: dict[str, float] = field(default_factory=dict)
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.config_hash:
            self.config_hash = config_hash(self.config)
        if self.git_commit is None:
            self.git_commit = _git_commit()
            self.git_dirty = _git_dirty()

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True, default=str)

    def save(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.to_json() + "\n", encoding="utf-8")
        return p
