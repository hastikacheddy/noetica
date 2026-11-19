"""Serialisation format for exchanging sensory *representations* (simulation only).

A :class:`SensoryMessage` carries a representation vector plus provenance. It
is a research data-exchange format and is **not** a stimulation command,
device instruction or protocol for acting on the nervous system.
"""

from noetica.communication.message import INTENDED_USE, SCHEMA_VERSION, SensoryMessage

__all__ = ["INTENDED_USE", "SCHEMA_VERSION", "SensoryMessage"]
