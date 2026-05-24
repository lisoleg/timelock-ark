"""Utility hash functions for Timelock Ark."""

import hashlib
from typing import Union


def sha256_hash(data: Union[str, bytes]) -> bytes:
    """Compute SHA-256 hash.

    Args:
        data: Input string (UTF-8 encoded) or bytes.

    Returns:
        32-byte SHA-256 digest.
    """
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).digest()


def sha512_hash(data: Union[str, bytes]) -> bytes:
    """Compute SHA-512 hash.

    Args:
        data: Input string (UTF-8 encoded) or bytes.

    Returns:
        64-byte SHA-512 digest.
    """
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha512(data).digest()


def sha256_hex(data: Union[str, bytes]) -> str:
    """Compute SHA-256 hash and return hex string."""
    return sha256_hash(data).hex()


def double_sha256(data: Union[str, bytes]) -> bytes:
    """Double SHA-256: SHA256(SHA256(data)), used in Bitcoin-style commitments."""
    return sha256_hash(sha256_hash(data))


def hmac_sha256(key: bytes, data: bytes) -> bytes:
    """Compute HMAC-SHA256."""
    import hmac
    return hmac.new(key, data, hashlib.sha256).digest()
