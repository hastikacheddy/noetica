"""Versioned, self-describing message envelope for representation vectors."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any

from noetica.provenance import DataOrigin, Modality

SCHEMA_VERSION = "0.1"
INTENDED_USE = "computational-research-only"
MAX_DIM = 65_536


@dataclass(frozen=True)
class SensoryMessage:
    """A representation vector in transit between research components.

    Fields are deliberately limited to *what* is represented, never *how* it
    might be delivered to a nervous system.
    """

    modality: Modality
    space: str
    vector: tuple[float, ...]
    origin: DataOrigin
    sender: str
    created_at: str = field(
        default_factory=lambda: dt.datetime.now(dt.UTC).isoformat(timespec="seconds")
    )
    schema_version: str = SCHEMA_VERSION
    intended_use: str = INTENDED_USE
    annotations: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "modality", Modality(self.modality))
        object.__setattr__(self, "origin", DataOrigin(self.origin))
        object.__setattr__(self, "vector", tuple(float(v) for v in self.vector))
        if not self.vector or len(self.vector) > MAX_DIM:
            raise ValueError(f"vector length must be in [1, {MAX_DIM}]")
        if not all(math.isfinite(v) for v in self.vector):
            raise ValueError("vector must be finite")
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema_version {self.schema_version!r}")
        if self.intended_use != INTENDED_USE:
            raise ValueError(
                "SensoryMessage is restricted to computational research use"
            )
        if not self.space or not self.sender:
            raise ValueError("`space` and `sender` are required")

    # ---------------------------------------------------------- encoding
    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "intended_use": self.intended_use,
            "modality": self.modality.value,
            "space": self.space,
            "origin": self.origin.value,
            "sender": self.sender,
            "created_at": self.created_at,
            "vector": list(self.vector),
            "annotations": dict(sorted(self.annotations.items())),
        }

    def canonical_bytes(self) -> bytes:
        """Deterministic byte encoding used for hashing and signing."""
        return json.dumps(
            self.to_dict(), sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")

    def digest(self) -> str:
        return hashlib.sha256(self.canonical_bytes()).hexdigest()

    def to_json(self) -> str:
        return self.canonical_bytes().decode("utf-8")

    @classmethod
    def from_json(cls, text: str) -> SensoryMessage:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("message must be a JSON object")
        allowed = {
            "schema_version",
            "intended_use",
            "modality",
            "space",
            "origin",
            "sender",
            "created_at",
            "vector",
            "annotations",
        }
        unknown = set(data) - allowed
        if unknown:
            raise ValueError(f"unknown fields: {sorted(unknown)}")
        data["vector"] = tuple(data["vector"])
        return cls(**data)
