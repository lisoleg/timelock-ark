"""API blueprints for Timelock Ark."""

from backend.api.timelock import timelock_bp
from backend.api.contract import contract_bp
from backend.api.sandbox import sandbox_bp
from backend.api.governance import governance_bp
from backend.api.account import account_bp
from backend.api.dashboard import dashboard_bp

__all__ = [
    "timelock_bp",
    "contract_bp",
    "sandbox_bp",
    "governance_bp",
    "account_bp",
    "dashboard_bp",
]
