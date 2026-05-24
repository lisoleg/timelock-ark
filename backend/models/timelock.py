"""TimeLock Chain and Lock Layer data models."""

import time
from backend.extensions import db


class TimeLockChain(db.Model):
    """Time-locked chain with L layers of progressive encryption.

    Represents a complete time-lock chain where each layer unlocks
    at a progressively later time, enabling gradual information disclosure.
    """

    __tablename__ = "time_lock_chains"

    id = db.Column(db.String(32), primary_key=True)
    name = db.Column(db.String(256), nullable=False)
    description = db.Column(db.Text, default="")
    total_layers = db.Column(db.Integer, nullable=False, default=1)

    # VDF parameters
    vdf_modulus_n = db.Column(db.Text, nullable=True)  # RSA modulus (as string)
    vdf_difficulty = db.Column(db.Integer, nullable=False, default=1000)

    # Hash chain commitment
    seed_hash = db.Column(db.Text, nullable=True)  # Original seed hash (hex)
    final_hash = db.Column(db.Text, nullable=True)  # H^N(seed) (hex)

    # Encrypted payload (serialized LayeredCiphertext JSON)
    encrypted_payload = db.Column(db.Text, nullable=True)

    # State
    status = db.Column(db.String(32), nullable=False, default="locked")
    # locked / partially_unlocked / fully_unlocked

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)
    updated_at = db.Column(db.Float, nullable=False, default=time.time)

    # Relationship: layers
    layers = db.relationship(
        "LockLayer", backref="chain", lazy="dynamic",
        order_by="LockLayer.layer_index",
    )

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "total_layers": self.total_layers,
            "vdf_difficulty": self.vdf_difficulty,
            "seed_hash": self.seed_hash,
            "final_hash": self.final_hash,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "layers": [layer.to_dict() for layer in self.layers],
        }


class LockLayer(db.Model):
    """Individual layer in a time-lock chain.

    Each layer has its own unlock time, VDF difficulty, and key material.
    Layer 0 is the outermost (first to decrypt), layer L-1 is innermost.
    """

    __tablename__ = "lock_layers"

    id = db.Column(db.String(32), primary_key=True)
    chain_id = db.Column(db.String(32), db.ForeignKey("time_lock_chains.id"), nullable=False)
    layer_index = db.Column(db.Integer, nullable=False)  # 0=outermost

    # Unlock schedule
    unlock_time = db.Column(db.Float, nullable=False)  # Unix timestamp
    time_offset_seconds = db.Column(db.Float, nullable=False, default=0)  # Offset from chain creation

    # VDF parameters for this layer
    vdf_t = db.Column(db.Integer, nullable=True)  # Number of squarings

    # Key derivation
    key_salt = db.Column(db.Text, nullable=True)  # PBKDF2 salt (hex)

    # Encryption artifacts
    nonce = db.Column(db.Text, nullable=True)  # GCM nonce (hex)
    ciphertext_hash = db.Column(db.Text, nullable=True)  # Hash of layer ciphertext

    # Merkle proof
    merkle_proof = db.Column(db.Text, nullable=True)  # JSON-serialized Merkle proof

    # State
    is_unlocked = db.Column(db.Boolean, nullable=False, default=False)
    unlocked_at = db.Column(db.Float, nullable=True)

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "chain_id": self.chain_id,
            "layer_index": self.layer_index,
            "unlock_time": self.unlock_time,
            "time_offset_seconds": self.time_offset_seconds,
            "vdf_t": self.vdf_t,
            "is_unlocked": self.is_unlocked,
            "unlocked_at": self.unlocked_at,
        }
