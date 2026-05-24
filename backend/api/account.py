"""Layered Account API blueprint."""

from flask import Blueprint, request, jsonify

from backend.extensions import db
from backend.models.account import LayeredAccount
from backend.models.event import GovernanceEvent
from crypto.utils.random import generate_uuid4

import json
import time

account_bp = Blueprint("account", __name__, url_prefix="/api/account")


@account_bp.route("/accounts/<account_id>", methods=["GET"])
def get_account(account_id: str):
    """Get account details."""
    account = LayeredAccount.query.get(account_id)
    if not account:
        return jsonify({"code": 404, "message": "Account not found", "data": None}), 404
    return jsonify({"code": 200, "message": "success", "data": account.to_dict()})


@account_bp.route("/accounts/<account_id>/deposit", methods=["POST"])
def deposit(account_id: str):
    """Deposit to a specific layer."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    account = LayeredAccount.query.get(account_id)
    if not account:
        return jsonify({"code": 404, "message": "Account not found", "data": None}), 404

    layer = data.get("layer", "l2")
    amount = data.get("amount", 0)

    if amount <= 0:
        return jsonify({"code": 400, "message": "Amount must be positive", "data": None}), 400

    if layer == "l1":
        account.l1_balance += amount
    elif layer == "l2":
        account.l2_balance += amount
    elif layer == "l3":
        account.l3_balance += amount
    else:
        return jsonify({"code": 400, "message": "Invalid layer (l1/l2/l3)", "data": None}), 400

    account.updated_at = time.time()
    db.session.commit()

    return jsonify({"code": 200, "message": "success", "data": account.to_dict()})


@account_bp.route("/accounts/<account_id>/withdraw", methods=["POST"])
def withdraw(account_id: str):
    """Withdraw from a specific layer."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    account = LayeredAccount.query.get(account_id)
    if not account:
        return jsonify({"code": 404, "message": "Account not found", "data": None}), 404

    layer = data.get("layer", "l2")
    amount = data.get("amount", 0)

    if amount <= 0:
        return jsonify({"code": 400, "message": "Amount must be positive", "data": None}), 400

    if layer == "l1":
        if account.l1_locked:
            return jsonify({"code": 403, "message": "L1 (survival) layer is locked and inalienable", "data": None}), 403
        if account.l1_balance < amount:
            return jsonify({"code": 400, "message": "Insufficient L1 balance", "data": None}), 400
        account.l1_balance -= amount
    elif layer == "l2":
        if account.l2_locked:
            return jsonify({"code": 403, "message": "L2 layer is locked", "data": None}), 403
        if account.l2_balance < amount:
            return jsonify({"code": 400, "message": "Insufficient L2 balance", "data": None}), 400
        account.l2_balance -= amount
    elif layer == "l3":
        if account.l3_balance < amount:
            return jsonify({"code": 400, "message": "Insufficient L3 balance", "data": None}), 400
        account.l3_balance -= amount
    else:
        return jsonify({"code": 400, "message": "Invalid layer (l1/l2/l3)", "data": None}), 400

    account.updated_at = time.time()
    db.session.commit()

    return jsonify({"code": 200, "message": "success", "data": account.to_dict()})


@account_bp.route("/accounts/<account_id>/transfer", methods=["POST"])
def transfer(account_id: str):
    """Transfer between layers within the same account."""
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "Request body required", "data": None}), 400

    account = LayeredAccount.query.get(account_id)
    if not account:
        return jsonify({"code": 404, "message": "Account not found", "data": None}), 404

    from_layer = data.get("from_layer", "l2")
    to_layer = data.get("to_layer", "l3")
    amount = data.get("amount", 0)

    if amount <= 0:
        return jsonify({"code": 400, "message": "Amount must be positive", "data": None}), 400

    if from_layer == to_layer:
        return jsonify({"code": 400, "message": "Source and destination layers must differ", "data": None}), 400

    # Cannot transfer out of L1 (survival rights are inalienable)
    if from_layer == "l1":
        return jsonify({"code": 403, "message": "Cannot transfer from L1 (survival rights are inalienable)", "data": None}), 403

    # Check source balance
    source_balance = getattr(account, f"{from_layer}_balance", None)
    if source_balance is None:
        return jsonify({"code": 400, "message": f"Invalid source layer: {from_layer}", "data": None}), 400
    if source_balance < amount:
        return jsonify({"code": 400, "message": f"Insufficient {from_layer} balance", "data": None}), 400

    dest_balance_attr = f"{to_layer}_balance"
    if not hasattr(account, dest_balance_attr):
        return jsonify({"code": 400, "message": f"Invalid destination layer: {to_layer}", "data": None}), 400

    # Execute transfer
    setattr(account, f"{from_layer}_balance", source_balance - amount)
    setattr(account, dest_balance_attr, getattr(account, dest_balance_attr) + amount)
    account.updated_at = time.time()
    db.session.commit()

    return jsonify({"code": 200, "message": "success", "data": account.to_dict()})
