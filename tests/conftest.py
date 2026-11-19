from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from noetica.provenance import DataOrigin, Modality
from noetica.representations import SensoryRepresentation

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture
def rng() -> np.random.Generator:
    return np.random.default_rng(1234)


@pytest.fixture
def synthetic_rep(rng: np.random.Generator) -> SensoryRepresentation:
    """Clearly SYNTHETIC test data. Never a stand-in for measured data."""
    return SensoryRepresentation(
        rng.normal(size=(40, 6)),
        modality=Modality.OLFACTORY,
        origin=DataOrigin.SYNTHETIC,
        sample_ids=[f"mol{i}" for i in range(40)],
        space="synthetic-6d",
    )
