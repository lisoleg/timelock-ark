"""Veto service — Human veto power (M102) and I/O approval.

Implements the human veto mechanism where carbon guardians can:
- Veto individual AGI outputs
- Batch veto multiple outputs
- Approve I/O requests through the audit gateway
"""

import json
import time
from typing import Dict, List, Optional

from backend.extensions import db
from backend.models.sandbox import IORequest, SandboxInstance
from backend.models.event import GovernanceEvent
from crypto.utils.random import generate_uuid4


class VetoService:
    """Service for human veto power and I/O approval."""

    def veto_output(
        self,
        io_request_id: str,
        veto_by: str = "carbon-guardian-001",
        reason: str = "",
    ) -> Dict:
        """Veto a single AGI output (M102).

        Args:
            io_request_id: The I/O request to veto.
            veto_by: Human guardian ID.
            reason: Reason for veto.

        Returns:
            Dict with veto result.
        """
        io_request = IORequest.query.get(io_request_id)
        if not io_request:
            return {"success": False, "error": "I/O request not found"}

        now = time.time()
        io_request.status = "vetoed"
        io_request.reviewed_by = veto_by
        io_request.review_comment = reason
        io_request.reviewed_at = now

        # Also update sandbox status if critical
        sandbox = SandboxInstance.query.get(io_request.sandbox_id)

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="veto",
            actor_id=veto_by,
            actor_type="carbon",
            target_type="io_request",
            target_id=io_request_id,
            description=f"I/O request vetoed by {veto_by}: {reason}",
            metadata_json=json.dumps({
                "sandbox_id": io_request.sandbox_id,
                "direction": io_request.direction,
                "request_type": io_request.request_type,
                "reason": reason,
            }),
            severity="warning",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "success": True,
            "vetoed_request": io_request.to_dict(),
        }

    def batch_veto(
        self,
        sandbox_id: str,
        veto_by: str = "carbon-guardian-001",
        reason: str = "",
        direction: Optional[str] = None,
    ) -> Dict:
        """Batch veto all pending I/O requests for a sandbox.

        Args:
            sandbox_id: Target sandbox.
            veto_by: Human guardian ID.
            reason: Reason for batch veto.
            direction: If specified, only veto requests of this direction.

        Returns:
            Dict with number of vetoed requests.
        """
        query = IORequest.query.filter_by(sandbox_id=sandbox_id, status="pending")
        if direction:
            query = query.filter_by(direction=direction)

        pending_requests = query.all()
        now = time.time()
        vetoed_count = 0

        for req in pending_requests:
            req.status = "vetoed"
            req.reviewed_by = veto_by
            req.review_comment = f"Batch veto: {reason}"
            req.reviewed_at = now
            vetoed_count += 1

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="batch_veto",
            actor_id=veto_by,
            actor_type="carbon",
            target_type="sandbox",
            target_id=sandbox_id,
            description=f"Batch veto: {vetoed_count} I/O requests vetoed",
            metadata_json=json.dumps({
                "vetoed_count": vetoed_count,
                "direction": direction,
                "reason": reason,
            }),
            severity="critical",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "success": True,
            "vetoed_count": vetoed_count,
            "sandbox_id": sandbox_id,
        }

    def approve_io(
        self,
        io_request_id: str,
        approved_by: str = "carbon-guardian-001",
        comment: str = "",
    ) -> Dict:
        """Approve an I/O request through the audit gateway.

        Args:
            io_request_id: The I/O request to approve.
            approved_by: Human guardian ID.
            comment: Approval comment.

        Returns:
            Dict with approval result.
        """
        io_request = IORequest.query.get(io_request_id)
        if not io_request:
            return {"success": False, "error": "I/O request not found"}

        if io_request.status != "pending":
            return {"success": False, "error": f"Request is {io_request.status}, not pending"}

        now = time.time()
        io_request.status = "approved"
        io_request.reviewed_by = approved_by
        io_request.review_comment = comment
        io_request.reviewed_at = now

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="approve_io",
            actor_id=approved_by,
            actor_type="carbon",
            target_type="io_request",
            target_id=io_request_id,
            description=f"I/O request approved by {approved_by}",
            severity="info",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "success": True,
            "approved_request": io_request.to_dict(),
        }
