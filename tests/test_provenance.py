from __future__ import annotations

from pathlib import Path

import pytest

from noetica.provenance import (
    Access,
    DataOrigin,
    DatasetManifest,
    FileRecord,
    Modality,
    OriginTag,
    sha256_file,
    verify_files,
)


def _manifest(**overrides: object) -> DatasetManifest:
    base: dict[str, object] = {
        "name": "toy",
        "version": "1",
        "modality": Modality.OLFACTORY,
        "origin": DataOrigin.SYNTHETIC,
        "description": "toy synthetic dataset",
        "source_url": "https://example.org",
        "license": "CC0-1.0",
        "access": Access.PUBLIC,
        "contains_human_data": False,
        "known_limitations": ("synthetic",),
    }
    base.update(overrides)
    return DatasetManifest(**base)  # type: ignore[arg-type]


def test_valid_manifest_has_no_errors() -> None:
    assert _manifest().validate() == []


def test_measured_requires_citation() -> None:
    errs = _manifest(origin=DataOrigin.MEASURED).validate()
    assert any("citation_doi" in e for e in errs)


def test_human_data_requires_ethics_reference() -> None:
    errs = _manifest(contains_human_data=True).validate()
    assert any("ethics_reference" in e for e in errs)


def test_bad_doi_and_hash_rejected() -> None:
    m = _manifest(citation_doi="not-a-doi", files=(FileRecord("a.csv", "xyz"),))
    errs = m.validate()
    assert any("not a DOI" in e for e in errs)
    assert any("invalid sha256" in e for e in errs)


def test_limitations_required() -> None:
    assert any(
        "known_limitations" in e for e in _manifest(known_limitations=()).validate()
    )


def test_roundtrip_dict() -> None:
    m = _manifest(files=(FileRecord("a.csv", "0" * 64),))
    assert DatasetManifest.from_dict(m.to_dict()) == m


def test_file_verification(tmp_path: Path) -> None:
    f = tmp_path / "a.csv"
    f.write_text("x,y\n1,2\n")
    m = _manifest(files=(FileRecord("a.csv", sha256_file(f)),))
    assert verify_files(m, tmp_path) == []
    f.write_text("tampered")
    assert verify_files(m, tmp_path) == ["checksum mismatch: a.csv"]
    f.unlink()
    assert verify_files(m, tmp_path) == ["missing: a.csv"]


def test_origin_tag_cannot_be_upgraded() -> None:
    tag = OriginTag(DataOrigin.PREDICTED, "model-x")
    with pytest.raises(ValueError):
        tag.derive("average", DataOrigin.MEASURED)
    assert tag.derive("average").lineage == ("average",)
