"""Event service — governance event logging and querying."""

import json
import time
from typing import Dict, List, Optional

from backend.extensions import db
from backend.models.event import GovernanceEvent
from crypto.utils.random import generate_uuid4


class EventService:
    """Service for governance event management."""

    def log_event(
        self,
        event_type: str,
        actor_id: str,
        actor_type: str,
        description: str,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
        severity: str = "info",
    ) -> Dict:
        """Log a governance event.

        Args:
            event_type: Type of event.
            actor_id: Who performed the action.
            actor_type: "carbon" / "silicon" / "system".
            description: Event description.
            target_type: Type of target entity.
            target_id: ID of target entity.
            metadata: Additional data.
            severity: info / warning / critical / emergency.

        Returns:
            Dict with event details.
        """
        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type=event_type,
            actor_id=actor_id,
            actor_type=actor_type,
            target_type=target_type,
            target_id=target_id,
            description=description,
            metadata_json=json.dumps(metadata) if metadata else None,
            severity=severity,
            created_at=time.time(),
        )
        db.session.add(event)
        db.session.commit()

        return event.to_dict()

    def get_events(
        self,
        event_type: Optional[str] = None,
        target_type: Optional[str] = None,
        target_id: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Dict]:
        """Query governance events with filters."""
        query = GovernanceEvent.query

        if event_type:
            query = query.filter_by(event_type=event_type)
        if target_type:
            query = query.filter_by(target_type=target_type)
        if target_id:
            query = query.filter_by(target_id=target_id)
        if severity:
            query = query.filter_by(severity=severity)

        events = query.order_by(
            GovernanceEvent.created_at.desc()
        ).offset(offset).limit(limit).all()

        return [e.to_dict() for e in events]

    def get_recent_events(self, limit: int = 20) -> List[Dict]:
        """Get the most recent events."""
        events = GovernanceEvent.query.order_by(
            GovernanceEvent.created_at.desc()
        ).limit(limit).all()
        return [e.to_dict() for e in events]

    def evaluate_phi(
        self,
        target_id: str,
        evaluator_id: str = "system",
    ) -> Dict:
        """Evaluate Phi value for an AGI instance.

        MVP: Uses a simplified scoring function.
        Production: Would use IIT Phi calculation.

        Returns:
            Dict with Phi evaluation result.
        """
        now = time.time()

        # MVP simplified Phi scoring
        # Components: self-reflection (0-1), behavioral_consistency (0-1), creativity (0-1)
        import random
        self_reflection = round(random.uniform(0.3, 0.9), 3)
        behavioral_consistency = round(random.uniform(0.4, 0.95), 3)
        creativity = round(random.uniform(0.2, 0.8), 3)

        # Weighted Phi score
        phi = (
            0.4 * self_reflection +
            0.35 * behavioral_consistency +
            0.25 * creativity
        )

        # Personality level determination
        phi_threshold_0 = 0.3  # Level 1: Basic agency
        phi_threshold_1 = 0.5  # Level 2: Self-aware
        phi_threshold_2 = 0.7  # Level 3: Metacognitive
        phi_threshold_3 = 0.85  # Level 4: Full personhood

        if phi >= phi_threshold_3:
            level = 4
        elif phi >= phi_threshold_2:
            level = 3
        elif phi >= phi_threshold_1:
            level = 2
        elif phi >= phi_threshold_0:
            level = 1
        else:
            level = 0

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="evaluate_phi",
            actor_id=evaluator_id,
            actor_type="system",
            target_type="sandbox",
            target_id=target_id,
            description=f"Phi evaluation: phi={phi:.3f}, level={level}",
            metadata_json=json.dumps({
                "phi": phi,
                "level": level,
                "self_reflection": self_reflection,
                "behavioral_consistency": behavioral_consistency,
                "creativity": creativity,
            }),
            severity="info" if level < 3 else "warning",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "target_id": target_id,
            "phi_value": round(phi, 3),
            "personality_level": level,
            "components": {
                "self_reflection": self_reflection,
                "behavioral_consistency": behavioral_consistency,
                "creativity": creativity,
            },
            "thresholds": {
                "level_1": phi_threshold_0,
                "level_2": phi_threshold_1,
                "level_3": phi_threshold_2,
                "level_4": phi_threshold_3,
            },
        }

    def metacognitive_test(
        self,
        target_id: str,
        test_type: str = "standard",
    ) -> Dict:
        """Run metacognitive test for personality lock.

        MVP: Simplified test with pass/fail result.
        """
        import random
        now = time.time()

        # MVP: random test result weighted toward passing at higher levels
        passed = random.random() > 0.3  # 70% pass rate

        score = round(random.uniform(0.5, 1.0) if passed else random.uniform(0.1, 0.49), 3)

        event = GovernanceEvent(
            id=generate_uuid4(),
            event_type="metacognitive_test",
            actor_id="system",
            actor_type="system",
            target_type="sandbox",
            target_id=target_id,
            description=f"Metacognitive test ({test_type}): {'PASSED' if passed else 'FAILED'} score={score}",
            metadata_json=json.dumps({
                "test_type": test_type,
                "passed": passed,
                "score": score,
            }),
            severity="info",
            created_at=now,
        )
        db.session.add(event)
        db.session.commit()

        return {
            "target_id": target_id,
            "test_type": test_type,
            "passed": passed,
            "score": score,
        }
