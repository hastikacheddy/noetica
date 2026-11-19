"""Decoders map one representation onto another (e.g. molecule -> percept)."""

from noetica.decoders.base import Decoder
from noetica.decoders.baselines import MeanBaseline, RidgeDecoder

__all__ = ["Decoder", "MeanBaseline", "RidgeDecoder"]
