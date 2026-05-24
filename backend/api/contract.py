"""Carbon-Silicon Entropy Contract API blueprint."""

from flask import Blueprint, request, jsonify

from backend.services.contract_service import ContractService

contract_bp = Blueprint("contract", __name__, url_prefix="/api/contract")
contract_service = ContractService()


@contract_bp.route("/deploy", methods=["POST"])
def deploy_contract():
    """Deploy a new Carbon-Silicon Entropy contract."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    name = data.get("name", "Carbon-Silicon Contract")
    human_id = data.get("human_id", "carbon-guardian-001")
    agi_id = data.get("agi_id", "silicon-agent-001")
    description = data.get("description", "")
    initial_energy = data.get("initial_energy", data.get("initial_e", 100.0))
    initial_entropy = data.get("initial_entropy", data.get("initial_s", 100.0))

    try:
        result = contract_service.deploy(
            name=name,
            human_id=human_id,
            agi_id=agi_id,
            description=description,
            initial_energy=initial_energy,
            initial_entropy=initial_entropy,
        )
        return jsonify({"code": 200, "message": "success", "data": result}), 201
    except Exception as e:
        return jsonify({"code": 500, "message": str(e), "data": None}), 500


@contract_bp.route("/contracts", methods=["GET"])
def list_contracts():
    """List all contracts."""
    contracts = contract_service.list_contracts()
    return jsonify({"code": 200, "message": "success", "data": contracts})


@contract_bp.route("/contracts/<contract_id>", methods=["GET"])
def get_contract(contract_id: str):
    """Get contract details."""
    contract = contract_service.get_contract(contract_id)
    if not contract:
        return jsonify({"code": 404, "message": "Contract not found", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": contract})


@contract_bp.route("/contracts/<contract_id>/exchange", methods=["POST"])
def execute_exchange(contract_id: str):
    """Execute an E <-> S exchange."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    result = contract_service.execute_exchange(
        contract_id=contract_id,
        energy_amount=data.get("energy_amount", data.get("e_amount", 0)),
        entropy_amount=data.get("entropy_amount", data.get("s_amount", 0)),
        human_utility_delta=data.get("human_utility_delta", 0),
        agi_utility_delta=data.get("agi_utility_delta", 0),
    )

    if result.get("success"):
        return jsonify({"code": 200, "message": "success", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Exchange failed"), "data": result}), 400


@contract_bp.route("/contracts/<contract_id>/verify-pareto", methods=["POST"])
def verify_pareto(contract_id: str):
    """Verify Pareto improvement status."""
    result = contract_service.verify_pareto(contract_id)
    if result.get("valid"):
        return jsonify({"code": 200, "message": "Pareto verified", "data": result})
    else:
        return jsonify({"code": 400, "message": "Pareto violation detected", "data": result}), 400
