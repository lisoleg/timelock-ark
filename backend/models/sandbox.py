"""Sandbox and IO Request data models.

Implements the Ark Sandbox: a restricted execution environment for AGI
with I/O audit gateway and human veto capability (M102).
"""

import time
from backend.extensions import db


class SandboxInstance(db.Model):
    """Ark Sandbox instance for AGI execution.

    AGI runs in a restricted environment with:
    - Resource quotas (CPU/MEM/NET/IO)
    - I/O audit gateway (all I/O goes through review)
    - Personality lock (Phi threshold + metacognitive test)
    - Human veto power (M102)
    """

    __tablename__ = "sandbox_instances"

    id = db.Column(db.String(32), primary_key=True)
    name = db.Column(db.String(256), nullable=False)

    # AGI identity
    agi_id = db.Column(db.String(64), nullable=False, default="silicon-agent-001")

    # Resource quotas (%)
    cpu_quota = db.Column(db.Float, nullable=False, default=80.0)
    mem_quota = db.Column(db.Float, nullable=False, default=80.0)
    net_quota = db.Column(db.Float, nullable=False, default=50.0)
    io_quota = db.Column(db.Float, nullable=False, default=60.0)

    # Current resource usage (%)
    cpu_usage = db.Column(db.Float, nullable=False, default=0.0)
    mem_usage = db.Column(db.Float, nullable=False, default=0.0)
    net_usage = db.Column(db.Float, nullable=False, default=0.0)
    io_usage = db.Column(db.Float, nullable=False, default=0.0)

    # Personality lock
    phi_value = db.Column(db.Float, nullable=False, default=0.0)  # Phi metric
    personality_level = db.Column(db.Integer, nullable=False, default=0)  # 0-4
    metacognitive_passed = db.Column(db.Boolean, nullable=False, default=False)

    # State
    status = db.Column(db.String(32), nullable=False, default="idle")
    # idle / running / paused / shutdown / vetoed

    # Contract reference
    contract_id = db.Column(db.String(32), nullable=True)

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)
    started_at = db.Column(db.Float, nullable=True)
    updated_at = db.Column(db.Float, nullable=False, default=time.time)

    # Relationship: IO requests
    io_requests = db.relationship(
        "IORequest", backref="sandbox", lazy="dynamic",
        order_by="IORequest.created_at.desc()",
    )

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "name": self.name,
            "agi_id": self.agi_id,
            "cpu_quota": self.cpu_quota,
            "mem_quota": self.mem_quota,
            "net_quota": self.net_quota,
            "io_quota": self.io_quota,
            "cpu_usage": self.cpu_usage,
            "mem_usage": self.mem_usage,
            "net_usage": self.net_usage,
            "io_usage": self.io_usage,
            "phi_value": self.phi_value,
            "personality_level": self.personality_level,
            "metacognitive_passed": self.metacognitive_passed,
            "status": self.status,
            "contract_id": self.contract_id,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "updated_at": self.updated_at,
        }


class IORequest(db.Model):
    """I/O request through the sandbox audit gateway.

    All AGI input/output must pass through the audit gateway.
    Requests can be: pending / approved / denied / vetoed.
    """

    __tablename__ = "io_requests"

    id = db.Column(db.String(32), primary_key=True)
    sandbox_id = db.Column(db.String(32), db.ForeignKey("sandbox_instances.id"), nullable=False)

    # Request details
    direction = db.Column(db.String(16), nullable=False)  # "inbound" / "outbound"
    request_type = db.Column(db.String(32), nullable=False)  # "read" / "write" / "execute" / "network"
    content_summary = db.Column(db.Text, nullable=True)  # Summary of request content
    content_hash = db.Column(db.String(64), nullable=True)  # SHA-256 hash of full content

    # Review state
    status = db.Column(db.String(32), nullable=False, default="pending")
    # pending / approved / denied / vetoed

    # Review details
    reviewed_by = db.Column(db.String(64), nullable=True)  # Human reviewer ID
    review_comment = db.Column(db.Text, nullable=True)
    reviewed_at = db.Column(db.Float, nullable=True)

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "sandbox_id": self.sandbox_id,
            "direction": self.direction,
            "request_type": self.request_type,
            "content_summary": self.content_summary,
            "content_hash": self.content_hash,
            "status": self.status,
            "reviewed_by": self.reviewed_by,
            "review_comment": self.review_comment,
            "reviewed_at": self.reviewed_at,
            "created_at": self.created_at,
        }
