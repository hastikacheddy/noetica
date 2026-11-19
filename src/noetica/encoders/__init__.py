"""Encoders map raw stimuli (molecules, descriptors, signals) to representations."""

from noetica.encoders.base import Encoder
from noetica.encoders.molecular import MorganFingerprintEncoder

__all__ = ["Encoder", "MorganFingerprintEncoder"]
