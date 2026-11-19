"""Machine-readable threat catalogue.

Mirrors the threat model in ``docs/ethics-and-safety.md``. Keeping it in code
lets tests assert that every threat has at least one mitigation and that the
documentation stays in sync.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ThreatCategory(StrEnum):
    UNAUTHORISED_STIMULATION = "unauthorised-stimulation"
    NEURAL_DATA_PRIVACY = "neural-data-privacy"
    SIGNAL_MANIPULATION = "signal-manipulation"
    MODEL_MISUSE = "model-misuse"
    RESEARCH_INTEGRITY = "research-integrity"


@dataclass(frozen=True)
class Threat:
    id: str
    category: ThreatCategory
    title: str
    asset: str
    description: str
    mitigations: tuple[str, ...]
    status: str  # "mitigated-in-code" | "policy" | "out-of-scope-phase-1"


THREATS: tuple[Threat, ...] = (
    Threat(
        "T1",
        ThreatCategory.UNAUTHORISED_STIMULATION,
        "Representation output used to drive a stimulator",
        "Physical safety of any person",
        "Predicted or decoded representations are repurposed as stimulation "
        "parameters for a neural or peripheral device without clinical oversight.",
        (
            "No stimulation, waveform or device-control code in the repository",
            "SensoryMessage enforces intended_use='computational-research-only'",
            "Contribution policy rejects stimulation protocols",
        ),
        "policy",
    ),
    Threat(
        "T2",
        ThreatCategory.NEURAL_DATA_PRIVACY,
        "Re-identification from neural or perceptual data",
        "Participant privacy",
        "Neural recordings and individual psychophysical profiles may reveal "
        "identity, health status or other sensitive attributes.",
        (
            "Raw and subject-level data are never committed (.gitignore, pre-commit)",
            "Manifests require ethics_reference when contains_human_data is true",
            "Restricted-access datasets referenced, never mirrored",
        ),
        "mitigated-in-code",
    ),
    Threat(
        "T3",
        ThreatCategory.SIGNAL_MANIPULATION,
        "Tampering with representations in transit",
        "Integrity of exchanged sensory representations",
        "An adversary modifies, replays or forges SensoryMessages between "
        "pipeline components, altering downstream predictions.",
        (
            "HMAC-SHA256 signing with key identifiers (noetica.security.integrity)",
            "Strict schema validation and unknown-field rejection on parse",
        ),
        "mitigated-in-code",
    ),
    Threat(
        "T4",
        ThreatCategory.SIGNAL_MANIPULATION,
        "Adversarial inputs to decoders",
        "Reliability of decoded percepts",
        "Small crafted perturbations to neural or molecular inputs yield large, "
        "targeted changes in decoded representations.",
        ("Robustness evaluation planned for Phase 3", "Uncertainty reporting required"),
        "out-of-scope-phase-1",
    ),
    Threat(
        "T5",
        ThreatCategory.MODEL_MISUSE,
        "Inference of private mental or health states",
        "Mental privacy",
        "Models trained to decode sensory experience are used to infer "
        "unconsented information (e.g. olfactory dysfunction as a disease marker).",
        (
            "Model cards must state permitted uses",
            "Ethics review required before training on human neural data",
        ),
        "policy",
    ),
    Threat(
        "T6",
        ThreatCategory.RESEARCH_INTEGRITY,
        "Predicted or synthetic data reported as measured",
        "Scientific validity",
        "Model outputs or simulations are mistaken for experimental observations.",
        (
            "DataOrigin typing on every representation",
            "Origin can never be upgraded from predicted/synthetic to measured",
            "Mixed-origin concatenation requires explicit opt-in",
        ),
        "mitigated-in-code",
    ),
)
