"""HMAC-SHA256 integrity and authenticity for :class:`SensoryMessage`.

Mitigates threat T3 (malicious signal manipulation) in simulation pipelines:
any modification of a signed message's content is detected. This provides
integrity and origin authentication between parties sharing a key; it does
not provide confidentiality (encrypt in transport) or non-repudiation.
"""

from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass

from noetica.communication import SensoryMessage

MIN_KEY_BYTES = 32


@dataclass(frozen=True)
class SignedMessage:
    message: SensoryMessage
    key_id: str
    signature: str  # hex HMAC-SHA256 over canonical bytes + key_id

    def to_json(self) -> str:
        return json.dumps(
            {
                "message": self.message.to_dict(),
                "key_id": self.key_id,
                "signature": self.signature,
            },
            sort_keys=True,
            separators=(",", ":"),
        )

    @classmethod
    def from_json(cls, text: str) -> SignedMessage:
        data = json.loads(text)
        msg = SensoryMessage.from_json(json.dumps(data["message"]))
        return cls(
            message=msg, key_id=str(data["key_id"]), signature=str(data["signature"])
        )


def _mac(message: SensoryMessage, key: bytes, key_id: str) -> str:
    payload = key_id.encode("utf-8") + b"\x00" + message.canonical_bytes()
    return hmac.new(key, payload, hashlib.sha256).hexdigest()


def sign(message: SensoryMessage, key: bytes, key_id: str) -> SignedMessage:
    if len(key) < MIN_KEY_BYTES:
        raise ValueError(f"key must be at least {MIN_KEY_BYTES} bytes")
    if not key_id:
        raise ValueError("key_id is required")
    return SignedMessage(message, key_id, _mac(message, key, key_id))


def verify(signed: SignedMessage, keys: dict[str, bytes]) -> bool:
    """Constant-time verification against a key ring ``{key_id: key}``."""
    key = keys.get(signed.key_id)
    if key is None:
        return False
    return hmac.compare_digest(
        _mac(signed.message, key, signed.key_id), signed.signature
    )
