"""Dashboard API blueprint — system overview and statistics."""

from flask import Blueprint, jsonify, request

from backend.extensions import db
from backend.models.timelock import TimeLockChain, LockLayer
from backend.models.contract import CarbonSiliconContract, ContractExchange
from backend.models.sandbox import SandboxInstance, IORequest
from backend.models.account import LayeredAccount
from backend.models.event import GovernanceEvent

import time

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.route("/stats", methods=["GET"])
def get_stats():
    """Get system statistics overview."""
    total_chains = TimeLockChain.query.count()
    active_contracts = CarbonSiliconContract.query.filter_by(status="active").count()
    running_sandboxes = SandboxInstance.query.filter_by(status="running").count()
    pending_io = IORequest.query.filter_by(status="pending").count()

    unlocked_layers = LockLayer.query.filter_by(is_unlocked=True).count()
    total_layers = LockLayer.query.count()

    total_exchanges = ContractExchange.query.count()
    total_events = GovernanceEvent.query.count()

    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "chains": {"total": total_chains},
            "layers": {"total": total_layers, "unlocked": unlocked_layers},
            "contracts": {"active": active_contracts},
            "sandboxes": {"running": running_sandboxes},
            "io_requests": {"pending": pending_io},
            "exchanges": {"total": total_exchanges},
            "events": {"total": total_events},
            "timestamp": time.time(),
        },
    })


@dashboard_bp.route("/timeline", methods=["GET"])
def get_timeline():
    """Get timeline of lock layers with unlock progress."""
    chains = TimeLockChain.query.order_by(TimeLockChain.created_at.desc()).limit(20).all()
    now = time.time()

    timeline = []
    for chain in chains:
        layers = LockLayer.query.filter_by(chain_id=chain.id).order_by(
            LockLayer.layer_index
        ).all()

        layer_progress = []
        for layer in layers:
            progress = 0.0
            if layer.is_unlocked:
                progress = 100.0
            elif now >= layer.unlock_time:
                progress = 100.0  # Time has passed, can be unlocked
            else:
                elapsed = now - (layer.unlock_time - layer.time_offset_seconds)
                if elapsed > 0 and layer.time_offset_seconds > 0:
                    progress = min(99.0, (elapsed / layer.time_offset_seconds) * 100)

            layer_progress.append({
                "layer_index": layer.layer_index,
                "unlock_time": layer.unlock_time,
                "is_unlocked": layer.is_unlocked,
                "progress": round(progress, 1),
                "remaining_seconds": max(0, layer.unlock_time - now),
            })

        timeline.append({
            "chain_id": chain.id,
            "chain_name": chain.name,
            "status": chain.status,
            "total_layers": chain.total_layers,
            "layers": layer_progress,
        })

    return jsonify({"code": 200, "message": "success", "data": timeline})


@dashboard_bp.route("/events", methods=["GET"])
def get_events():
    """Get recent governance events."""
    limit = min(50, max(1, int(request.args.get("limit", 20))))
    events = GovernanceEvent.query.order_by(
        GovernanceEvent.created_at.desc()
    ).limit(limit).all()

    return jsonify({
        "code": 200,
        "message": "success",
        "data": [e.to_dict() for e in events],
    })


@dashboard_bp.route("/alerts", methods=["GET"])
def get_alerts():
    """Get critical/warning alerts."""
    alerts = GovernanceEvent.query.filter(
        GovernanceEvent.severity.in_(["critical", "emergency", "warning"])
    ).order_by(
        GovernanceEvent.created_at.desc()
    ).limit(20).all()

    return jsonify({
        "code": 200,
        "message": "success",
        "data": [a.to_dict() for a in alerts],
    })
