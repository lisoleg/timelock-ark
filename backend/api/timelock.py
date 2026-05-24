"""TimeLock Chain API blueprint."""

from flask import Blueprint, request, jsonify

from backend.extensions import db
from backend.services.timelock_service import TimeLockService

timelock_bp = Blueprint("timelock", __name__, url_prefix="/api/timelock")
timelock_service = TimeLockService()


@timelock_bp.route("/chains", methods=["POST"])
def create_chain():
    """Create a new time-lock chain."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    name = data.get("name")
    if not name:
        return jsonify({"code": 400, "message": "name is required", "data": None}), 400

    layers_raw = data.get("layers", 1)
    layer_configs = data.get("layer_configs")
    plaintext_str = data.get("plaintext", data.get("data", "Timelock Ark Secret"))
    description = data.get("description", "")

    # Build layer configs if not provided
    if not layer_configs:
        layer_configs = []
        # layers can be either an integer (count) or a list of config dicts
        if isinstance(layers_raw, list):
            for i, lc in enumerate(layers_raw):
                layer_configs.append({
                    "time_offset_seconds": lc.get("unlock_time", 3600 * (i + 1)),
                    "vdf_difficulty": lc.get("vdf_difficulty", data.get("vdf_difficulty", 1000)),
                    "description": lc.get("description", f"Layer {i + 1}"),
                })
        else:
            num_layers = int(layers_raw)
            for i in range(num_layers):
                offset = data.get("time_offset_seconds", 3600 * (i + 1))
                difficulty = data.get("vdf_difficulty", 1000)
                layer_configs.append({
                    "time_offset_seconds": offset * (i + 1),
                    "vdf_difficulty": difficulty,
                })

    try:
        result = timelock_service.create_chain(
            name=name,
            plaintext=plaintext_str.encode("utf-8"),
            layer_configs=layer_configs,
            description=description,
        )
        return jsonify({"code": 200, "message": "success", "data": result}), 201
    except Exception as e:
        return jsonify({"code": 500, "message": str(e), "data": None}), 500


@timelock_bp.route("/chains", methods=["GET"])
def list_chains():
    """List all time-lock chains."""
    chains = timelock_service.list_chains()
    return jsonify({"code": 200, "message": "success", "data": chains})


@timelock_bp.route("/chains/<chain_id>", methods=["GET"])
def get_chain(chain_id: str):
    """Get chain details."""
    chain = timelock_service.get_chain(chain_id)
    if not chain:
        return jsonify({"code": 404, "message": "Chain not found", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": chain})


@timelock_bp.route("/chains/<chain_id>/decrypt/<int:layer_index>", methods=["POST"])
def try_decrypt(chain_id: str, layer_index: int):
    """Attempt to decrypt a layer."""
    data = request.get_json() or {}
    vdf_output = data.get("vdf_output")

    result = timelock_service.try_decrypt(
        chain_id=chain_id,
        layer_index=layer_index,
        vdf_output=vdf_output.encode() if isinstance(vdf_output, str) else vdf_output,
    )

    if result.get("success") or result.get("is_unlocked"):
        return jsonify({"code": 200, "message": "success", "data": result})
    else:
        return jsonify({"code": 400, "message": result.get("error", "Decryption failed"), "data": result}), 400


@timelock_bp.route("/chains/<chain_id>/verify", methods=["POST"])
def verify_integrity(chain_id: str):
    """Verify chain integrity."""
    result = timelock_service.verify_integrity(chain_id)
    if result.get("valid"):
        return jsonify({"code": 200, "message": "Chain integrity verified", "data": result})
    else:
        return jsonify({"code": 400, "message": "Integrity check failed", "data": result}), 400


@timelock_bp.route("/chains/<chain_id>/proof/<int:layer_index>", methods=["GET"])
def get_merkle_proof(chain_id: str, layer_index: int):
    """Get Merkle proof for a layer."""
    result = timelock_service.get_merkle_proof(chain_id, layer_index)
    if "error" in result:
        return jsonify({"code": 404, "message": result["error"], "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": result})
