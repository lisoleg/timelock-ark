"""Carbon-Silicon Entropy Contract service.

Implements the E <-> S exchange with Pareto improvement verification.
Based on M75 (Carbon-Silicon Entropy Contract) from the Ark paper.
"""

import json
import time
from typing import Dict, List, Optional

from backend.extensions import db
from backend.models.contract import CarbonSiliconContract, ContractExchange
from backend.models.account import LayeredAccount
from backend.models.event import GovernanceEvent
from crypto.utils.random import generate_uuid4


class ContractService:
    """Service for managing Carbon-Silicon Entropy contracts."""

    def deploy(
        self,
        name: str,
        human_id: str = "carbon-guardian-001",
        agi_id: str = "silicon-agent-001",
        description: str = "",
        initial_energy: float = 100.0,
        initial_entropy: float = 100.0,
    ) -> Dict:
        """Deploy a new Carbon-Silicon Entropy contract.

        Creates the contract plus associated layered accounts for both parties.

        Args:
            name: Contract name.
            human_id: Human party identifier.
            agi_id: AGI party identifier.
            description: Contract description.
            initial_energy: Initial energy allocation.
            initial_entropy: Initial entropy allocation.

        Returns:
            Dict with contract and account details.
        """
        now = time.time()
        contract_id = generate_uuid4()

        # Create contract
        contract = CarbonSiliconContract(
            id=contract_id,
            name=name,
            description=description,
            human_id=human_id,
            agi_id=agi_id,
            energy_balance=initial_energy,
            entropy_balance=initial_entropy,
            human_utility=initial_energy,
            agi_utility=initial_entropy,
            last_human_utility=initial_energy,
            last_agi_utility=initial_entropy,
            status="active",
            created_at=now,
            activated_at=now,
            updated_at=now,
        )
        db.session.add(contract)

        # Create layered accounts for both parties
        human_account_id = generate_uuid4()
        human_account = LayeredAccount(
            id=human_account_id,
            owner_id=human_id,
            owner_type="carbon",
            l1_balance=initial_energy * 0.4,  # 40% survival
            l2_balance=initial_energy * 0.4,  # 40% operations
            l3_balance=initial_energy * 0.2,  # 20% liability
            contract_id=contract_id,
            created_at=now,
            updated_at=now,
        )
        db.session.add(human_account)

        agi_account_id = generate_uuid4()
        agi_account = LayeredAccount(
            id=agi_account_id,
            owner_id=agi_id,
            owner_type="silicon",
            l1_balance=initial_entropy * 0.4,
            l2_balance=initial_entropy * 0.4,
            l3_balance=initial_entropy * 0.2,
            contract_id=contract_id,
            created_at=now,
            updated_at=now,
        )
        db.session.add(agi_account)

        contract.account_id = human_account_id

        # Log event
        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="contract_deploy",
            actor_id=human_id,
            actor_type="carbon",
            target_type="contract",
            target_id=contract_id,
            description=f"Contract '{name}' deployed: {human_id} <-> {agi_id}",
            metadata_json=json.dumps({
                "human_account": human_account_id,
                "agi_account": agi_account_id,
                "initial_energy": initial_energy,
                "initial_entropy": initial_entropy,
            }),
            severity="info",
            created_at=now,
        )
        db.session.add(event)

        db.session.commit()

        result = contract.to_dict()
        result["human_account"] = human_account.to_dict()
        result["agi_account"] = agi_account.to_dict()
        return result

    def get_contract(self, contract_id: str) -> Optional[Dict]:
        """Get contract details."""
        contract = CarbonSiliconContract.query.get(contract_id)
        if not contract:
            return None
        return contract.to_dict()

    def list_contracts(self) -> List[Dict]:
        """List all contracts."""
        contracts = CarbonSiliconContract.query.order_by(
            CarbonSiliconContract.created_at.desc()
        ).all()
        return [c.to_dict() for c in contracts]

    def execute_exchange(
        self,
        contract_id: str,
        energy_amount: float,
        entropy_amount: float,
        human_utility_delta: float = 0.0,
        agi_utility_delta: float = 0.0,
    ) -> Dict:
        """Execute an E <-> S exchange on a contract.

        Pareto verification: both parties must be no worse off.

        Args:
            contract_id: Contract ID.
            energy_amount: Energy provided by human (>0).
            entropy_amount: Entropy (negentropy) provided by AGI (>0).
            human_utility_delta: Human utility change from this exchange.
            agi_utility_delta: AGI utility change from this exchange.

        Returns:
            Dict with exchange result and Pareto verification.
        """
        contract = CarbonSiliconContract.query.get(contract_id)
        if not contract:
            return {"success": False, "error": "Contract not found"}

        if contract.status != "active":
            return {"success": False, "error": f"Contract is {contract.status}, not active"}

        now = time.time()

        # Pareto verification: both utilities must not decrease
        new_human_utility = contract.human_utility + human_utility_delta
        new_agi_utility = contract.agi_utility + agi_utility_delta

        is_pareto = (
            new_human_utility >= contract.last_human_utility
            and new_agi_utility >= contract.last_agi_utility
        )

        if not is_pareto:
            # Log failed exchange attempt
            event = GovernanceEvent(
                id=generate_uuid4(),
                event_type="exchange_rejected",
                actor_id="system",
                actor_type="system",
                target_type="contract",
                target_id=contract_id,
                description=f"Exchange rejected: Pareto violation",
                metadata_json=json.dumps({
                    "human_utility_delta": human_utility_delta,
                    "agi_utility_delta": agi_utility_delta,
                }),
                severity="warning",
                created_at=now,
            )
            db.session.add(event)
            db.session.commit()

            return {
                "success": False,
                "error": "Pareto improvement violated: exchange would make a party worse off",
                "is_pareto_improvement": False,
                "human_utility_before": contract.last_human_utility,
                "agi_utility_before": contract.last_agi_utility,
                "human_utility_after": new_human_utility,
                "agi_utility_after": new_agi_utility,
            }

        # Execute exchange
        contract.energy_balance += energy_amount
        contract.entropy_balance += entropy_amount
        contract.human_utility = new_human_utility
        contract.agi_utility = new_agi_utility
        contract.last_human_utility = new_human_utility
        contract.last_agi_utility = new_agi_utility
        contract.exchange_count += 1
        contract.updated_at = now

        # Record exchange
        exchange_id = generate_uuid4()
        exchange = ContractExchange(
            id=exchange_id,
            contract_id=contract_id,
            energy_amount=energy_amount,
            entropy_amount=entropy_amount,
            human_utility_delta=human_utility_delta,
            agi_utility_delta=agi_utility_delta,
            is_pareto_improvement=True,
            created_at=now,
        )
        db.session.add(exchange)

        # Log event
        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="contract_exchange",
            actor_id="system",
            actor_type="system",
            target_type="contract",
            target_id=contract_id,
            description=f"E={energy_amount} <-> S={entropy_amount} exchange executed",
            metadata_json=json.dumps({
                "exchange_id": exchange_id,
                "energy": energy_amount,
                "entropy": entropy_amount,
            }),
            severity="info",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "success": True,
            "exchange_id": exchange_id,
            "is_pareto_improvement": True,
            "contract": contract.to_dict(),
        }

    def verify_pareto(self, contract_id: str) -> Dict:
        """Verify Pareto improvement status of a contract.

        Checks all exchanges to ensure no party was made worse off.
        """
        contract = CarbonSiliconContract.query.get(contract_id)
        if not contract:
            return {"valid": False, "error": "Contract not found"}

        exchanges = ContractExchange.query.filter_by(contract_id=contract_id).all()

        all_pareto = all(e.is_pareto_improvement for e in exchanges)

        return {
            "valid": all_pareto,
            "contract_id": contract_id,
            "total_exchanges": len(exchanges),
            "pareto_violations": sum(1 for e in exchanges if not e.is_pareto_improvement),
            "current_human_utility": contract.human_utility,
            "current_agi_utility": contract.agi_utility,
        }
