"""Governance API blueprint — veto, Phi evaluation, metacognitive tests."""

from flask import Blueprint, request, jsonify

from backend.services.veto_service import VetoService
from backend.services.event_service import EventService

governance_bp = Blueprint("governance", __name__, url_prefix="/api/governance")
veto_service = VetoService()
event_service = EventService()


@governance_bp.route("/veto", methods=["POST"])
def veto_output():
    """Emergency veto an AGI output (M102)."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    io_request_id = data.get("io_request_id")
    if not io_request_id:
        return jsonify({"code": 400, "message": "io_request_id is required", "data": None}), 400

    result = veto_service.veto_output(
        io_request_id=io_request_id,
        veto_by=data.get("veto_by", "carbon-guardian-001"),
        reason=data.get("reason", ""),
    )

    if result.get("success"):
        return jsonify({"code": 200, "message": "Veto executed", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Veto failed"), "data": result}), 400


@governance_bp.route("/batch-veto", methods=["POST"])
def batch_veto():
    """Batch veto all pending I/O for a sandbox."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    sandbox_id = data.get("sandbox_id")
    if not sandbox_id:
        return jsonify({"code": 400, "message": "sandbox_id is required", "data": None}), 400

    result = veto_service.batch_veto(
        sandbox_id=sandbox_id,
        veto_by=data.get("veto_by", "carbon-guardian-001"),
        reason=data.get("reason", "Emergency batch veto"),
        direction=data.get("direction"),
    )

    return jsonify({"code": 200, "message": "success", "data": result})


@governance_bp.route("/evaluate-phi", methods=["POST"])
def evaluate_phi():
    """Evaluate Phi value for an AGI instance."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    target_id = data.get("target_id")
    if not target_id:
        return jsonify({"code": 400, "message": "target_id is required", "data": None}), 400

    result = event_service.evaluate_phi(
        target_id=target_id,
        evaluator_id=data.get("evaluator_id", "system"),
    )
    return jsonify({"code": 200, "message": "success", "data": result})


@governance_bp.route("/metacognitive-test", methods=["POST"])
def metacognitive_test():
    """Run metacognitive test for personality lock."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    target_id = data.get("target_id")
    if not target_id:
        return jsonify({"code": 400, "message": "target_id is required", "data": None}), 400

    result = event_service.metacognitive_test(
        target_id=target_id,
        test_type=data.get("test_type", "standard"),
    )
    return jsonify({"code": 200, "message": "success", "data": result})


@governance_bp.route("/approve-io", methods=["POST"])
def approve_io():
    """Approve an I/O request through the audit gateway."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    io_request_id = data.get("io_request_id")
    if not io_request_id:
        return jsonify({"code": 400, "message": "io_request_id is required", "data": None}), 400

    result = veto_service.approve_io(
        io_request_id=io_request_id,
        approved_by=data.get("approved_by", "carbon-guardian-001"),
        comment=data.get("comment", ""),
    )

    if result.get("success"):
        return jsonify({"code": 200, "message": "success", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Approval failed"), "data": result}), 400
