"""Carbon-Silicon Entropy Contract data model.

Implements the E_human <-> S_AGI exchange contract with Pareto verification.
Based on M75 from the Ark Covenant paper.
"""

import time
from backend.extensions import db


class CarbonSiliconContract(db.Model):
    """Carbon-Silicon Entropy Contract: E <-> S exchange with Pareto guarantee.

    Human provides ordered energy E, AGI provides negentropy S.
    Every exchange must be a Pareto improvement: neither party is worse off.
    """

    __tablename__ = "cs_contracts"

    id = db.Column(db.String(32), primary_key=True)
    name = db.Column(db.String(256), nullable=False)
    description = db.Column(db.Text, default="")

    # Parties
    human_id = db.Column(db.String(64), nullable=False, default="carbon-guardian-001")
    agi_id = db.Column(db.String(64), nullable=False, default="silicon-agent-001")

    # Exchange state
    energy_balance = db.Column(db.Float, nullable=False, default=0.0)  # E: positive = human provided
    entropy_balance = db.Column(db.Float, nullable=False, default=0.0)  # S: positive = AGI provided

    # Utility tracking (for Pareto verification)
    human_utility = db.Column(db.Float, nullable=False, default=0.0)
    agi_utility = db.Column(db.Float, nullable=False, default=0.0)
    last_human_utility = db.Column(db.Float, nullable=False, default=0.0)
    last_agi_utility = db.Column(db.Float, nullable=False, default=0.0)

    # Contract state machine
    status = db.Column(db.String(32), nullable=False, default="draft")
    # draft / active / suspended / completed / vetoed

    # Layered account reference
    account_id = db.Column(db.String(32), nullable=True)

    # Personality lock reference
    personality_lock_id = db.Column(db.String(32), nullable=True)

    # Blockchain
    on_chain_address = db.Column(db.String(128), nullable=True)
    deploy_tx_hash = db.Column(db.String(128), nullable=True)

    # Exchange count
    exchange_count = db.Column(db.Integer, nullable=False, default=0)

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)
    activated_at = db.Column(db.Float, nullable=True)
    updated_at = db.Column(db.Float, nullable=False, default=time.time)

    # Relationship: exchanges
    exchanges = db.relationship(
        "ContractExchange", backref="contract", lazy="dynamic",
        order_by="ContractExchange.created_at",
    )

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "human_id": self.human_id,
            "agi_id": self.agi_id,
            "energy_balance": self.energy_balance,
            "entropy_balance": self.entropy_balance,
            "human_utility": self.human_utility,
            "agi_utility": self.agi_utility,
            "status": self.status,
            "account_id": self.account_id,
            "personality_lock_id": self.personality_lock_id,
            "on_chain_address": self.on_chain_address,
            "exchange_count": self.exchange_count,
            "created_at": self.created_at,
            "activated_at": self.activated_at,
            "updated_at": self.updated_at,
        }


class ContractExchange(db.Model):
    """Individual E <-> S exchange record within a contract."""

    __tablename__ = "contract_exchanges"

    id = db.Column(db.String(32), primary_key=True)
    contract_id = db.Column(db.String(32), db.ForeignKey("cs_contracts.id"), nullable=False)

    # Exchange amounts
    energy_amount = db.Column(db.Float, nullable=False, default=0.0)  # E provided by human
    entropy_amount = db.Column(db.Float, nullable=False, default=0.0)  # S provided by AGI

    # Utility delta (for Pareto check)
    human_utility_delta = db.Column(db.Float, nullable=False, default=0.0)
    agi_utility_delta = db.Column(db.Float, nullable=False, default=0.0)

    # Pareto verification
    is_pareto_improvement = db.Column(db.Boolean, nullable=False, default=False)

    # Timestamps
    created_at = db.Column(db.Float, nullable=False, default=time.time)

    def to_dict(self):
        """Serialize to dict."""
        return {
            "id": self.id,
            "contract_id": self.contract_id,
            "energy_amount": self.energy_amount,
            "entropy_amount": self.entropy_amount,
            "human_utility_delta": self.human_utility_delta,
            "agi_utility_delta": self.agi_utility_delta,
            "is_pareto_improvement": self.is_pareto_improvement,
            "created_at": self.created_at,
        }
