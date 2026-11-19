"""Repository-level invariants: structure, manifests, and citation integrity."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml

from noetica.provenance import DatasetManifest

REQUIRED = [
    "README.md",
    "LICENSE",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "pyproject.toml",
    ".gitignore",
    ".pre-commit-config.yaml",
    "docs/vision.md",
    "docs/research-agenda.md",
    "docs/scientific-foundations.md",
    "docs/literature-review.md",
    "docs/open-problems.md",
    "docs/ethics-and-safety.md",
    "docs/architecture.md",
    "docs/roadmap.md",
    "research/olfactory",
    "research/gustatory",
    "research/somatosensory",
    "research/thermal",
    "research/neural-representations",
    "research/cross-modal",
    "src/noetica/representations",
    "src/noetica/encoders",
    "src/noetica/decoders",
    "src/noetica/alignment",
    "src/noetica/neural_models",
    "src/noetica/communication",
    "src/noetica/security",
    "src/noetica/evaluation",
    "datasets/README.md",
    "datasets/manifests",
    "datasets/provenance",
    "experiments/olfactory",
    "experiments/gustatory",
    "experiments/multimodal",
    "experiments/cross_subject",
    "notebooks",
    "configs",
    "tests",
    "papers/literature",
    "papers/manuscripts",
    "papers/figures",
    ".github/workflows/ci.yml",
    ".github/ISSUE_TEMPLATE",
    ".github/PULL_REQUEST_TEMPLATE.md",
]

# DOIs may contain balanced parentheses, e.g. 10.1016/0092-8674(91)90418-X
DOI_RE = re.compile(
    r"doi\.org/(10\.\d{4,9}/(?:[^\s()\]>\"']|\([^\s()]*\))+)", re.IGNORECASE
)


@pytest.mark.parametrize("rel", REQUIRED)
def test_required_path_exists(repo_root: Path, rel: str) -> None:
    assert (repo_root / rel).exists(), rel


def test_all_manifests_validate(repo_root: Path) -> None:
    files = sorted((repo_root / "datasets" / "manifests").glob("*.yaml"))
    assert files, "expected at least one manifest"
    for f in files:
        errs = DatasetManifest.from_yaml(f).validate()
        assert errs == [], f"{f.name}: {errs}"


def _verified_dois(repo_root: Path) -> set[str]:
    lit = repo_root / "papers" / "literature"
    registry = yaml.safe_load((lit / "registry.yaml").read_text(encoding="utf-8"))
    report = json.loads((lit / "verification.json").read_text(encoding="utf-8"))
    ok = {r["doi"].lower() for r in report["results"] if r["ok"]}
    reg = {r["doi"].lower() for r in registry["references"]}
    assert reg <= ok, f"unverified registry entries: {sorted(reg - ok)}"
    return reg


def test_every_cited_doi_is_registered_and_verified(repo_root: Path) -> None:
    verified = _verified_dois(repo_root)
    sources = [
        repo_root / "README.md",
        *(repo_root / "docs").glob("*.md"),
        *(repo_root / "research").rglob("*.md"),
        *(repo_root / "datasets").rglob("*.md"),
        *(repo_root / "experiments").rglob("*.md"),
    ]
    missing: list[str] = []
    for src in sources:
        for doi in DOI_RE.findall(src.read_text(encoding="utf-8")):
            if doi.rstrip(".,;").lower() not in verified:
                missing.append(f"{src.relative_to(repo_root)}: {doi}")
    assert not missing, "cited DOIs not in verified registry:\n" + "\n".join(missing)
