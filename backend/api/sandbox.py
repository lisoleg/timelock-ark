"""Sandbox API blueprint."""

from flask import Blueprint, request, jsonify

from backend.services.sandbox_service import SandboxService

sandbox_bp = Blueprint("sandbox", __name__, url_prefix="/api/sandbox")
sandbox_service = SandboxService()


@sandbox_bp.route("/instances", methods=["POST"])
def create_instance():
    """Create a new sandbox instance."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    # Extract resource_limits dict if provided
    resource_limits = data.get("resource_limits", {})
    result = sandbox_service.create_instance(
        name=data.get("name", "Ark Sandbox"),
        agi_id=data.get("agi_id", "silicon-agent-001"),
        cpu_quota=resource_limits.get("cpu", data.get("cpu_quota", 80.0)),
        mem_quota=resource_limits.get("memory", resource_limits.get("mem", data.get("mem_quota", 80.0))),
        net_quota=resource_limits.get("network", resource_limits.get("net", data.get("net_quota", 50.0))),
        io_quota=resource_limits.get("io", data.get("io_quota", 60.0)),
        contract_id=data.get("contract_id"),
    )
    # Auto-start the sandbox after creation
    sandbox_service.start_instance(result["id"])
    return jsonify({"code": 200, "message": "success", "data": result}), 201


@sandbox_bp.route("/instances", methods=["GET"])
def list_instances():
    """List all sandbox instances."""
    instances = sandbox_service.list_instances()
    return jsonify({"code": 200, "message": "success", "data": instances})


@sandbox_bp.route("/instances/<sandbox_id>", methods=["GET"])
def get_instance(sandbox_id: str):
    """Get sandbox details."""
    instance = sandbox_service.get_instance(sandbox_id)
    if not instance:
        return jsonify({"code": 404, "message": "Sandbox not found", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": instance})


@sandbox_bp.route("/instances/<sandbox_id>/io-request", methods=["POST"])
def submit_io_request(sandbox_id: str):
    """Submit an I/O request."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    result = sandbox_service.submit_io_request(
        sandbox_id=sandbox_id,
        direction=data.get("direction", "outbound"),
        request_type=data.get("request_type", "read"),
        content_summary=data.get("content_summary", ""),
        content_hash=data.get("content_hash", ""),
    )

    if result.get("success"):
        return jsonify({"code": 200, "message": "success", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Failed"), "data": result}), 400


@sandbox_bp.route("/instances/<sandbox_id>/io-requests", methods=["GET"])
def get_io_requests(sandbox_id: str):
    """Get I/O requests for a sandbox."""
    status = request.args.get("status")
    requests = sandbox_service.get_io_requests(sandbox_id, status=status)
    return jsonify({"code": 200, "message": "success", "data": requests})


@sandbox_bp.route("/instances/<sandbox_id>/shutdown", methods=["POST"])
def shutdown_instance(sandbox_id: str):
    """Shutdown a sandbox instance."""
    data = request.get_json() or {}
    result = sandbox_service.shutdown_instance(
        sandbox_id=sandbox_id,
        reason=data.get("reason", ""),
    )

    if result.get("success"):
        return jsonify({"code": 200, "message": "success", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Failed"), "data": result}), 400
