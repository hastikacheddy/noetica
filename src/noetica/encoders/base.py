"""Encoder interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Generic, TypeVar

from noetica.representations import SensoryRepresentation

StimulusT = TypeVar("StimulusT")


class Encoder(ABC, Generic[StimulusT]):
    """Map a sequence of stimuli to a :class:`SensoryRepresentation`.

    Encoders that learn parameters must be fitted on training data only;
    ``transform`` must never see test-set statistics during ``fit``.
    """

    #: name of the representational space this encoder produces
    space: str = "unspecified"

    def fit(self, stimuli: Sequence[StimulusT]) -> Encoder[StimulusT]:
        """Learn parameters (no-op for fixed encoders)."""
        return self

    @abstractmethod
    def transform(
        self, stimuli: Sequence[StimulusT], ids: Sequence[str] | None = None
    ) -> SensoryRepresentation:
        """Encode ``stimuli`` into a representation."""

    def fit_transform(
        self, stimuli: Sequence[StimulusT], ids: Sequence[str] | None = None
    ) -> SensoryRepresentation:
        return self.fit(stimuli).transform(stimuli, ids)
