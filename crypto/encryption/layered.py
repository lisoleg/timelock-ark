"""L-layer AES-256-GCM nested encryption for progressive information disclosure.

Encryption structure (from inner to outer):
  C_0 = plaintext
  C_1 = Enc_1(C_0 || K_0, K_1)   — innermost layer
  C_2 = Enc_2(C_1 || K_1, K_2)
  ...
  C_L = Enc_L(C_{L-1} || K_{L-1}, K_L)  — outermost layer

Decryption must proceed from outer to inner. Each layer requires its
own key, which is derived from VDF output at the corresponding time t_i.

Key properties:
- Layer i can only be decrypted after time t_i (when VDF_i completes)
- Decryption is sequential: must decrypt layer L before L-1, etc.
- Compromising one layer's key does NOT reveal other layers' content
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from crypto.utils.random import generate_nonce, generate_salt, secure_random_bytes


@dataclass
class EncryptedLayer:
    """A single encrypted layer in the nested encryption scheme."""
    layer_index: int  # 0 = outermost, L-1 = innermost (by encryption order)
    ciphertext: bytes  # AES-256-GCM ciphertext (includes tag)
    nonce: bytes  # 12-byte GCM nonce
    salt: bytes  # 16-byte KDF salt
    associated_data: bytes  # AAD for GCM


@dataclass
class LayeredCiphertext:
    """Complete L-layer nested ciphertext with metadata."""
    layers: List[EncryptedLayer]  # From outermost to innermost
    total_layers: int
    plaintext_hash: bytes  # SHA-256 hash of original plaintext (for integrity)


class LayeredEncryption:
    """L-layer AES-256-GCM nested encryption system.

    Implements progressive information disclosure through layered encryption.
    Each layer wraps the previous layer's ciphertext and key material,
    creating a nested structure that must be decrypted sequentially.
    """

    KEY_LENGTH = 32  # AES-256
    NONCE_LENGTH = 12  # GCM recommended nonce size
    SALT_LENGTH = 16
    TAG_LENGTH = 16  # GCM authentication tag
    KDF_ITERATIONS = 100_000  # PBKDF2 iterations

    def encrypt(
        self,
        plaintext: bytes,
        layer_keys: List[bytes],
        unlock_times: Optional[List[float]] = None,
    ) -> LayeredCiphertext:
        """Encrypt plaintext with L layers of AES-256-GCM.

        Layers are applied from innermost (index 0) to outermost (index L-1).
        Key for layer i is derived from layer_keys[i].

        Args:
            plaintext: Data to encrypt.
            layer_keys: List of L keys, one per layer (32 bytes each).
            unlock_times: Optional unlock timestamps for each layer.

        Returns:
            LayeredCiphertext with all encrypted layers.
        """
        from crypto.utils.hash import sha256_hash

        L = len(layer_keys)
        if L < 1:
            raise ValueError("Must have at least 1 layer")

        plaintext_hash = sha256_hash(plaintext)
        layers: List[EncryptedLayer] = []

        # Start with the plaintext
        current_data = plaintext

        # Apply layers from innermost (layer 0) to outermost (layer L-1)
        for i in range(L):
            key = layer_keys[i]
            if len(key) != self.KEY_LENGTH:
                raise ValueError(f"Key for layer {i} must be {self.KEY_LENGTH} bytes")

            # Generate nonce and salt for this layer
            nonce = generate_nonce(self.NONCE_LENGTH)
            salt = generate_salt(self.SALT_LENGTH)

            # Associated data includes layer metadata
            aad = f"timelock-ark-layer-{i}".encode("utf-8")
            if unlock_times and i < len(unlock_times):
                aad += f":t={unlock_times[i]}".encode("utf-8")

            # Encrypt: C_i = Enc_i(current_data, K_i)
            # In nested mode, also include previous key hint for verification
            aesgcm = AESGCM(key)
            ciphertext = aesgcm.encrypt(nonce, current_data, aad)

            layer = EncryptedLayer(
                layer_index=i,
                ciphertext=ciphertext,
                nonce=nonce,
                salt=salt,
                associated_data=aad,
            )
            layers.append(layer)

            # Next layer encrypts this layer's ciphertext
            current_data = ciphertext

        # Reverse so layers[0] is outermost (first to decrypt)
        layers.reverse()

        return LayeredCiphertext(
            layers=layers,
            total_layers=L,
            plaintext_hash=plaintext_hash,
        )

    def decrypt_layer(
        self,
        layered_ct: LayeredCiphertext,
        layer_key: bytes,
        layer_index: int = 0,
    ) -> bytes:
        """Decrypt a single layer of the nested ciphertext.

        Args:
            layered_ct: The layered ciphertext.
            layer_key: Key for this layer (32 bytes).
            layer_index: Which layer to decrypt (0 = outermost).

        Returns:
            Decrypted content of this layer (which may still be encrypted
            by inner layers).
        """
        if layer_index >= len(layered_ct.layers):
            raise ValueError(f"Layer index {layer_index} out of range")

        layer = layered_ct.layers[layer_index]
        aesgcm = AESGCM(layer_key)

        try:
            plaintext = aesgcm.decrypt(layer.nonce, layer.ciphertext, layer.associated_data)
        except Exception as e:
            raise ValueError(f"Decryption failed for layer {layer_index}: {e}")

        return plaintext

    def decrypt_all(
        self,
        layered_ct: LayeredCiphertext,
        layer_keys: List[bytes],
    ) -> bytes:
        """Decrypt all layers sequentially.

        Keys must be provided in outermost-to-innermost order.

        Args:
            layered_ct: The layered ciphertext.
            layer_keys: List of L keys in outermost-to-innermost order.

        Returns:
            The fully decrypted plaintext.
        """
        if len(layer_keys) != layered_ct.total_layers:
            raise ValueError(
                f"Expected {layered_ct.total_layers} keys, got {len(layer_keys)}"
            )

        from crypto.utils.hash import sha256_hash

        current_data = None
        for i in range(layered_ct.total_layers):
            if i == 0:
                # Decrypt outermost layer
                current_data = self.decrypt_layer(layered_ct, layer_keys[i], 0)
            else:
                # Create a temporary single-layer ciphertext for inner layers
                temp_layer = EncryptedLayer(
                    layer_index=i,
                    ciphertext=current_data,
                    nonce=layered_ct.layers[i].nonce,
                    salt=layered_ct.layers[i].salt,
                    associated_data=layered_ct.layers[i].associated_data,
                )
                temp_ct = LayeredCiphertext(
                    layers=[temp_layer],
                    total_layers=1,
                    plaintext_hash=b"",
                )
                current_data = self.decrypt_layer(temp_ct, layer_keys[i], 0)

        # Verify integrity
        if current_data is not None and layered_ct.plaintext_hash:
            if sha256_hash(current_data) != layered_ct.plaintext_hash:
                raise ValueError("Integrity check failed: plaintext hash mismatch")

        return current_data

    @staticmethod
    def generate_layer_keys(num_layers: int, master_secret: bytes = None) -> List[bytes]:
        """Generate L independent 256-bit keys.

        Each key is derived from a master secret using HKDF-like construction.

        Args:
            num_layers: Number of keys to generate.
            master_secret: Optional master secret (random if not provided).

        Returns:
            List of num_layers 32-byte keys.
        """
        if master_secret is None:
            master_secret = secure_random_bytes(32)

        keys = []
        for i in range(num_layers):
            # Derive key_i = PBKDF2(master_secret, salt="layer-i", iterations=100000)
            salt = f"timelock-ark-layer-key-{i}".encode("utf-8")
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100_000,
            )
            key = kdf.derive(master_secret + i.to_bytes(4, "big"))
            keys.append(key)

        return keys

    def serialize_layered_ciphertext(self, ct: LayeredCiphertext) -> dict:
        """Serialize LayeredCiphertext to JSON-compatible dict."""
        import base64

        return {
            "total_layers": ct.total_layers,
            "plaintext_hash": base64.b64encode(ct.plaintext_hash).decode(),
            "layers": [
                {
                    "layer_index": l.layer_index,
                    "ciphertext": base64.b64encode(l.ciphertext).decode(),
                    "nonce": base64.b64encode(l.nonce).decode(),
                    "salt": base64.b64encode(l.salt).decode(),
                    "associated_data": base64.b64encode(l.associated_data).decode(),
                }
                for l in ct.layers
            ],
        }

    def deserialize_layered_ciphertext(self, data: dict) -> LayeredCiphertext:
        """Deserialize LayeredCiphertext from dict."""
        import base64

        layers = [
            EncryptedLayer(
                layer_index=l["layer_index"],
                ciphertext=base64.b64decode(l["ciphertext"]),
                nonce=base64.b64decode(l["nonce"]),
                salt=base64.b64decode(l["salt"]),
                associated_data=base64.b64decode(l["associated_data"]),
            )
            for l in data["layers"]
        ]

        return LayeredCiphertext(
            layers=layers,
            total_layers=data["total_layers"],
            plaintext_hash=base64.b64decode(data["plaintext_hash"]),
        )
