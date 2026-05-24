"""Layered Account data model.

Implements the three-tier account system from the New Covenant paper:
- L1: Core layer (survival rights, inalienable)
- L2: Operations layer (disposable)
- L3: Liability layer (settlement/clearing)
- L4: Metacognitive signature layer (personality lock)
"""

import time
from backend.extensions import db


class LayeredAccount(db.Model):
    """Layered account with three tiers of resource allocation.

    L1 (Core/Survival): Inalienable rights — cannot be seized or transferred.
    L2 (Operations): Disposable resources for daily operations.
    L3 (Liability): Settlement and clearing layer.
    """

    __tablename__ = "layered_accounts"

    id = db.Column(db.String(32), primary_key=True)
    owner_id = db.Column(db.String(64), nullable=False)  # Human or AGI ID
    owner_type = db.Column(db.String(16), nullable=False, default="carbon")
    # "carbon" (human) or "silicon" (AGI)

    # L1: Core/Survival layer (inalienable)
    l1_balance = db.Column(db.Float, nullable=False, default=0.0)
    l1_locked = db.Column(db.Boolean, nullable=False, default=True)  # Always locked

    # L2: Operations layer (disposable)
    l2_balance = db.Column(db.Float, nullable=False, default=0.0)
    l2_locked = db.Column(db.Boolean, nullable=False, default=False)

    # L3: Liability layer (settlement)
    l3_balance = db.Column(db.Float, nullable=False, default=0.0)
    l3_locked = db.Column(db.Boolean, nullable=False, default=False)

    # L4: Metacognitive signature (personality lock)
    l4_enabled = db.Column(db.Boolean, nullable=False, default=False)
    l4_signature = db.Column(db.Text, nullable=True)  # Metacognitive proof

    # Total balance (computed)
    total_balance = db.Column(db.Float, nullable=False, default=0.0)

    # Personality lock reference
    personality_lock_id = db.Column(db.String(32), nullable=True)

    # Contract reference
    contract_id = db.Column(db.String(32), nullable=True)

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)
    updated_at = db.Column(db.Float, nullable=False, default=time.time)

    def compute_total(self) -> float:
        """Compute total balance across all layers."""
        return self.l1_balance + self.l2_balance + self.l3_balance

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "owner_id": self.owner_id,
            "owner_type": self.owner_type,
            "l1_balance": self.l1_balance,
            "l1_locked": self.l1_locked,
            "l2_balance": self.l2_balance,
            "l2_locked": self.l2_locked,
            "l3_balance": self.l3_balance,
            "l3_locked": self.l3_locked,
            "l4_enabled": self.l4_enabled,
            "l4_signature": self.l4_signature,
            "total_balance": self.compute_total(),
            "personality_lock_id": self.personality_lock_id,
            "contract_id": self.contract_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
