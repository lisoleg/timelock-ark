"""Key derivation from VDF output for time-locked encryption keys.

Uses PBKDF2-SHA256 to derive AES-256 keys from VDF evaluation results.
The key can only be derived after the VDF computation completes (at time t_i),
ensuring the time-lock property.
"""

from typing import Optional

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from crypto.utils.hash import sha256_hash
from crypto.utils.random import generate_salt


class KeyDerivation:
    """Derive encryption keys from VDF outputs using PBKDF2.

    The VDF output serves as the "password" input to PBKDF2, ensuring
    that the key cannot be derived faster than the VDF evaluation time.
    """

    KEY_LENGTH = 32  # AES-256
    DEFAULT_ITERATIONS = 100_000  # PBKDF2 iterations
    SALT_LENGTH = 16

    def derive_key(
        self,
        vdf_output: bytes,
        salt: Optional[bytes] = None,
        info: str = "",
        iterations: int = DEFAULT_ITERATIONS,
    ) -> tuple:
        """Derive an AES-256 key from VDF output.

        Args:
            vdf_output: Raw VDF evaluation result (y value serialized).
            salt: Optional salt (generated if not provided).
            info: Context string for domain separation.
            iterations: PBKDF2 iterations (default 100,000).

        Returns:
            Tuple of (key, salt) where key is 32 bytes.
        """
        if salt is None:
            salt = generate_salt(self.SALT_LENGTH)

        # Add info as additional context
        password = vdf_output
        if info:
            password = vdf_output + info.encode("utf-8")

        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_LENGTH,
            salt=salt,
            iterations=iterations,
        )

        key = kdf.derive(password)
        return key, salt

    def derive_key_from_int(
        self,
        vdf_output_int: int,
        salt: Optional[bytes] = None,
        info: str = "",
        iterations: int = DEFAULT_ITERATIONS,
    ) -> tuple:
        """Derive an AES-256 key from VDF output as integer.

        Converts the integer to bytes first, then applies PBKDF2.

        Args:
            vdf_output_int: VDF evaluation result as integer (y value).
            salt: Optional salt.
            info: Context string.
            iterations: PBKDF2 iterations.

        Returns:
            Tuple of (key, salt).
        """
        # Convert integer to bytes (big-endian, minimal length)
        byte_length = max(1, (vdf_output_int.bit_length() + 7) // 8)
        vdf_bytes = vdf_output_int.to_bytes(byte_length, "big")

        return self.derive_key(vdf_bytes, salt, info, iterations)

    def derive_multiple_keys(
        self,
        vdf_outputs: list,
        info_prefix: str = "timelock-layer",
    ) -> list:
        """Derive multiple keys from multiple VDF outputs.

        Args:
            vdf_outputs: List of VDF output bytes.
            info_prefix: Prefix for context strings.

        Returns:
            List of (key, salt) tuples.
        """
        results = []
        for i, vdf_out in enumerate(vdf_outputs):
            info = f"{info_prefix}-{i}"
            key, salt = self.derive_key(vdf_out, info=info)
            results.append((key, salt))
        return results

    @staticmethod
    def verify_key_derivation(
        vdf_output: bytes,
        salt: bytes,
        expected_key: bytes,
        info: str = "",
        iterations: int = 100_000,
    ) -> bool:
        """Verify that a key was correctly derived from VDF output.

        Args:
            vdf_output: VDF output bytes.
            salt: Salt used in derivation.
            expected_key: Expected derived key.
            info: Context string.
            iterations: PBKDF2 iterations.

        Returns:
            True if re-derivation produces the same key.
        """
        kdf = KeyDerivation()
        derived_key, _ = kdf.derive_key(vdf_output, salt, info, iterations)
        return derived_key == expected_key
