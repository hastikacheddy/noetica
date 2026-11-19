"""NOETICA: computational research on shared representations of sensory experience.

This package is a research toolkit. It does not interface with, or generate
commands for, any neural device or stimulator.
"""

from noetica.provenance import DataOrigin, DatasetManifest, Modality
from noetica.reproducibility import RunRecord, set_global_seed

__version__ = "0.1.0.dev0"

__all__ = [
    "DataOrigin",
    "DatasetManifest",
    "Modality",
    "RunRecord",
    "__version__",
    "set_global_seed",
]
