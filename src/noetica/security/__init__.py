"""Integrity protection and the project threat model for neural/sensory data."""

from noetica.security.integrity import SignedMessage, sign, verify
from noetica.security.threat_model import THREATS, Threat, ThreatCategory

__all__ = ["THREATS", "SignedMessage", "Threat", "ThreatCategory", "sign", "verify"]
