"""Governance Event data model.

Tracks all governance actions: veto, approval, Phi evaluation,
metacognitive tests, VCG votes, and contract state changes.
"""

import time
from backend.extensions import db


class GovernanceEvent(db.Model):
    """Governance event log for the Ark system.

    Records all significant governance actions for audit trail and
    transparency. Events are append-only (immutable).
    """

    __tablename__ = "governance_events"

    id = db.Column(db.String(32), primary_key=True)

    # Event classification
    event_type = db.Column(db.String(64), nullable=False)
    # Types: veto / batch_veto / approve_io / evaluate_phi /
    #        metacognitive_test / contract_deploy / contract_exchange /
    #        sandbox_create / sandbox_shutdown / personality_lock / transfer

    # Actor
    actor_id = db.Column(db.String(64), nullable=False)  # Who performed the action
    actor_type = db.Column(db.String(16), nullable=False)  # "carbon" / "silicon" / "system"

    # Target
    target_type = db.Column(db.String(64), nullable=True)  # "sandbox" / "contract" / "account" / "io_request"
    target_id = db.Column(db.String(64), nullable=True)  # ID of affected entity

    # Event details
    description = db.Column(db.Text, nullable=True)
    metadata_json = db.Column(db.Text, nullable=True)  # JSON-encoded extra data

    # Severity
    severity = db.Column(db.String(16), nullable=False, default="info")
    # info / warning / critical / emergency

    # Timestamp
    created_at = db.Column(db.Float, nullable=False, default=time.time)

    def to_dict(self):
        """Serialize to dict."""
        import json
        meta = None
        if self.metadata_json:
            try:
                meta = json.loads(self.metadata_json)
            except (json.JSONDecodeError, TypeError):
                meta = self.metadata_json

        return {
            "id": self.id,
            "event_type": self.event_type,
            "actor_id": self.actor_id,
            "actor_type": self.actor_type,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "description": self.description,
            "metadata": meta,
            "severity": self.severity,
            "created_at": self.created_at,
        }
