"""Secure random number generation for cryptographic operations."""

import os
from typing import Optional


def secure_random_bytes(n: int) -> bytes:
    """Generate cryptographically secure random bytes.

    Args:
        n: Number of bytes to generate.

    Returns:
        n random bytes from os.urandom().
    """
    return os.urandom(n)


def secure_random_int(min_val: int, max_val: int) -> int:
    """Generate a cryptographically secure random integer in [min_val, max_val).

    Uses rejection sampling to avoid modulo bias.
    """
    import secrets
    return secrets.randbelow(max_val - min_val) + min_val


def secure_random_hex(n: int) -> str:
    """Generate n cryptographically secure random bytes as hex string."""
    return secure_random_bytes(n).hex()


def generate_salt(length: int = 16) -> bytes:
    """Generate a random salt for key derivation."""
    return secure_random_bytes(length)


def generate_nonce(length: int = 12) -> bytes:
    """Generate a random nonce for AES-GCM (12 bytes recommended)."""
    return secure_random_bytes(length)


def generate_seed(length: int = 32) -> bytes:
    """Generate a random seed for hash chains or VDF."""
    return secure_random_bytes(length)


def generate_uuid4() -> str:
    """Generate a UUID4 string without hyphens."""
    import uuid
    return uuid.uuid4().hex
