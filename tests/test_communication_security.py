from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path

import pytest

from noetica.communication import SensoryMessage
from noetica.provenance import DataOrigin, Modality
from noetica.security import THREATS, sign, verify
from noetica.security.integrity import SignedMessage

KEY = b"k" * 32


def _msg(**kw: object) -> SensoryMessage:
    base: dict[str, object] = {
        "modality": Modality.OLFACTORY,
        "space": "dream-21",
        "vector": (0.1, 0.2, 0.3),
        "origin": DataOrigin.PREDICTED,
        "sender": "unit-test",
        "created_at": "2026-01-01T00:00:00+00:00",
    }
    base.update(kw)
    return SensoryMessage(**base)  # type: ignore[arg-type]


def test_json_roundtrip() -> None:
    m = _msg()
    assert SensoryMessage.from_json(m.to_json()) == m


def test_message_validation() -> None:
    with pytest.raises(ValueError):
        _msg(vector=())
    with pytest.raises(ValueError):
        _msg(vector=(float("nan"),))
    with pytest.raises(ValueError):
        _msg(intended_use="stimulation")
    bad = json.loads(_msg().to_json()) | {"amplitude_ma": 1.0}
    with pytest.raises(ValueError, match="unknown fields"):
        SensoryMessage.from_json(json.dumps(bad))


def test_sign_verify_and_tamper_detection() -> None:
    signed = sign(_msg(), KEY, "lab-key-1")
    assert verify(signed, {"lab-key-1": KEY})
    assert verify(SignedMessage.from_json(signed.to_json()), {"lab-key-1": KEY})
    tampered = dataclasses.replace(signed, message=_msg(vector=(0.1, 0.2, 0.31)))
    assert not verify(tampered, {"lab-key-1": KEY})
    assert not verify(signed, {"other": KEY})
    with pytest.raises(ValueError):
        sign(_msg(), b"short", "k")


def test_threat_model_complete_and_documented(repo_root: Path) -> None:
    doc = (repo_root / "docs" / "ethics-and-safety.md").read_text(encoding="utf-8")
    ids = [t.id for t in THREATS]
    assert len(ids) == len(set(ids))
    for t in THREATS:
        assert t.mitigations, f"{t.id} has no mitigation"
        assert re.search(rf"\b{t.id}\b", doc), (
            f"{t.id} missing from ethics-and-safety.md"
        )
