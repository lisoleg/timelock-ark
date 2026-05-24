"""Blockchain service — simulated on-chain operations for MVP.

In production, this would interact with actual Solidity contracts deployed
on Hardhat/Ethereum. For MVP, we simulate all blockchain operations locally.
"""

import json
import time
from typing import Dict, Optional

from crypto.utils.random import generate_uuid4, secure_random_hex


class BlockchainService:
    """Simulated blockchain service for MVP.

    Provides the same interface as a real blockchain interaction layer,
    but all operations are local simulations with mock receipts.
    """

    def __init__(self):
        self._deployed_contracts = {}
        self._transactions = []

    def deploy_contract(
        self,
        contract_name: str,
        constructor_args: Optional[Dict] = None,
        deployer: str = "0xCarbonGuardian",
    ) -> Dict:
        """Simulate contract deployment.

        Returns:
            Dict with mock deployment receipt.
        """
        now = time.time()
        address = "0x" + secure_random_hex(20)
        tx_hash = "0x" + secure_random_hex(32)

        receipt = {
            "contract_name": contract_name,
            "contract_address": address,
            "deployer": deployer,
            "transaction_hash": tx_hash,
            "block_number": len(self._transactions) + 1,
            "gas_used": 2_500_000,
            "status": "success",
            "deployed_at": now,
            "constructor_args": constructor_args or {},
        }

        self._deployed_contracts[address] = receipt
        self._transactions.append(receipt)

        return receipt

    def call_contract(
        self,
        contract_address: str,
        method: str,
        args: Optional[Dict] = None,
        caller: str = "0xCaller",
        value: float = 0.0,
    ) -> Dict:
        """Simulate a contract method call.

        Returns:
            Dict with mock transaction receipt.
        """
        now = time.time()
        tx_hash = "0x" + secure_random_hex(32)

        receipt = {
            "contract_address": contract_address,
            "method": method,
            "args": args or {},
            "caller": caller,
            "value": value,
            "transaction_hash": tx_hash,
            "block_number": len(self._transactions) + 1,
            "gas_used": 150_000,
            "status": "success",
            "timestamp": now,
        }

        self._transactions.append(receipt)
        return receipt

    def get_contract_info(self, contract_address: str) -> Optional[Dict]:
        """Get deployed contract info."""
        return self._deployed_contracts.get(contract_address)

    def get_transaction(self, tx_hash: str) -> Optional[Dict]:
        """Get transaction by hash."""
        for tx in self._transactions:
            if tx.get("transaction_hash") == tx_hash:
                return tx
        return None

    def get_deployed_contracts(self) -> list:
        """List all deployed contracts."""
        return list(self._deployed_contracts.values())

    def get_transactions(self, limit: int = 50) -> list:
        """Get recent transactions."""
        return self._transactions[-limit:]
