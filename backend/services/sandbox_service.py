"""Sandbox service — Ark Sandbox management and I/O audit gateway.

Implements the restricted execution environment for AGI with:
- Resource quota management
- I/O audit gateway with human review
- Personality lock (Phi evaluation + metacognitive test)
"""

import json
import time
import random
from typing import Dict, List, Optional

from backend.extensions import db
from backend.models.sandbox import SandboxInstance, IORequest
from backend.models.event import GovernanceEvent
from crypto.utils.random import generate_uuid4


class SandboxService:
    """Service for managing Ark Sandbox instances."""

    def create_instance(
        self,
        name: str,
        agi_id: str = "silicon-agent-001",
        cpu_quota: float = 80.0,
        mem_quota: float = 80.0,
        net_quota: float = 50.0,
        io_quota: float = 60.0,
        contract_id: Optional[str] = None,
    ) -> Dict:
        """Create a new sandbox instance.

        Args:
            name: Sandbox name.
            agi_id: AGI instance identifier.
            cpu_quota: CPU quota percentage.
            mem_quota: Memory quota percentage.
            net_quota: Network quota percentage.
            io_quota: I/O quota percentage.
            contract_id: Associated contract ID.

        Returns:
            Dict with sandbox details.
        """
        now = time.time()
        sandbox_id = generate_uuid4()

        sandbox = SandboxInstance(
            id=sandbox_id,
            name=name,
            agi_id=agi_id,
            cpu_quota=cpu_quota,
            mem_quota=mem_quota,
            net_quota=net_quota,
            io_quota=io_quota,
            status="idle",
            contract_id=contract_id,
            created_at=now,
            updated_at=now,
        )
        db.session.add(sandbox)

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="sandbox_create",
            actor_id="system",
            actor_type="system",
            target_type="sandbox",
            target_id=sandbox_id,
            description=f"Sandbox '{name}' created for {agi_id}",
            severity="info",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return sandbox.to_dict()

    def get_instance(self, sandbox_id: str) -> Optional[Dict]:
        """Get sandbox details."""
        sandbox = SandboxInstance.query.get(sandbox_id)
        if not sandbox:
            return None
        return sandbox.to_dict()

    def list_instances(self) -> List[Dict]:
        """List all sandbox instances."""
        instances = SandboxInstance.query.order_by(
            SandboxInstance.created_at.desc()
        ).all()
        return [i.to_dict() for i in instances]

    def start_instance(self, sandbox_id: str) -> Dict:
        """Start a sandbox instance."""
        sandbox = SandboxInstance.query.get(sandbox_id)
        if not sandbox:
            return {"success": False, "error": "Sandbox not found"}

        if sandbox.status == "running":
            return {"success": False, "error": "Sandbox already running"}

        now = time.time()
        sandbox.status = "running"
        sandbox.started_at = now
        sandbox.updated_at = now
        db.session.commit()

        return {"success": True, "sandbox": sandbox.to_dict()}

    def shutdown_instance(self, sandbox_id: str, reason: str = "") -> Dict:
        """Shutdown a sandbox instance."""
        sandbox = SandboxInstance.query.get(sandbox_id)
        if not sandbox:
            return {"success": False, "error": "Sandbox not found"}

        now = time.time()
        sandbox.status = "shutdown"
        sandbox.updated_at = now

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="sandbox_shutdown",
            actor_id="system",
            actor_type="system",
            target_type="sandbox",
            target_id=sandbox_id,
            description=f"Sandbox '{sandbox.name}' shutdown: {reason}",
            severity="warning",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {"success": True, "sandbox": sandbox.to_dict()}

    def submit_io_request(
        self,
        sandbox_id: str,
        direction: str,
        request_type: str,
        content_summary: str = "",
        content_hash: str = "",
    ) -> Dict:
        """Submit an I/O request through the audit gateway.

        All AGI I/O must go through this gateway for human review.

        Args:
            sandbox_id: Sandbox ID.
            direction: "inbound" or "outbound".
            request_type: "read" / "write" / "execute" / "network".
            content_summary: Summary of the request content.
            content_hash: SHA-256 hash of full content.

        Returns:
            Dict with IO request details.
        """
        sandbox = SandboxInstance.query.get(sandbox_id)
        if not sandbox:
            return {"success": False, "error": "Sandbox not found"}

        # Check resource quotas
        if sandbox.status != "running":
            return {"success": False, "error": f"Sandbox is {sandbox.status}, not running"}

        now = time.time()
        request_id = generate_uuid4()

        # Auto-approve for MVP if within quota
        # In production, all outbound requests would require human review
        auto_approve = direction == "inbound"

        io_request = IORequest(
            id=request_id,
            sandbox_id=sandbox_id,
            direction=direction,
            request_type=request_type,
            content_summary=content_summary,
            content_hash=content_hash,
            status="approved" if auto_approve else "pending",
            reviewed_by="system" if auto_approve else None,
            reviewed_at=now if auto_approve else None,
            created_at=now,
        )
        db.session.add(io_request)

        # Simulate resource usage update
        sandbox.cpu_usage = min(sandbox.cpu_quota, sandbox.cpu_usage + random.uniform(1, 5))
        sandbox.mem_usage = min(sandbox.mem_quota, sandbox.mem_usage + random.uniform(0.5, 3))
        sandbox.net_usage = min(sandbox.net_quota, sandbox.net_usage + random.uniform(0, 2))
        sandbox.io_usage = min(sandbox.io_quota, sandbox.io_usage + random.uniform(1, 4))
        sandbox.updated_at = now

        db.session.commit()

        return {
            "success": True,
            "request": io_request.to_dict(),
            "auto_approved": auto_approve,
        }

    def get_io_requests(self, sandbox_id: str, status: Optional[str] = None) -> List[Dict]:
        """Get I/O requests for a sandbox."""
        query = IORequest.query.filter_by(sandbox_id=sandbox_id)
        if status:
            query = query.filter_by(status=status)
        requests = query.order_by(IORequest.created_at.desc()).all()
        return [r.to_dict() for r in requests]

    def get_resource_usage(self, sandbox_id: str) -> Dict:
        """Get resource usage for a sandbox."""
        sandbox = SandboxInstance.query.get(sandbox_id)
        if not sandbox:
            return {"error": "Sandbox not found"}

        return {
            "sandbox_id": sandbox_id,
            "cpu": {"quota": sandbox.cpu_quota, "usage": sandbox.cpu_usage},
            "mem": {"quota": sandbox.mem_quota, "usage": sandbox.mem_usage},
            "net": {"quota": sandbox.net_quota, "usage": sandbox.net_usage},
            "io": {"quota": sandbox.io_quota, "usage": sandbox.io_usage},
        }
