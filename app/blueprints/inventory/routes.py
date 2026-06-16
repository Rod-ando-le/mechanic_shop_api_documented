# app/blueprints/inventory/routes.py
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select

from app.blueprints.inventory import inventory_bp
from app.blueprints.inventory.schemas import inventory_schema, inventories_schema
from app.models import db, Inventory


# CREATE a new part
@inventory_bp.route("/", methods=["POST"])
def create_part():
    try:
        data = inventory_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    new_part = Inventory(name=data["name"], price=data["price"])
    db.session.add(new_part)
    db.session.commit()
    return inventory_schema.jsonify(new_part), 201


# READ all parts
@inventory_bp.route("/", methods=["GET"])
def get_parts():
    parts = db.session.execute(select(Inventory)).scalars().all()
    return inventories_schema.jsonify(parts), 200


# READ a single part
@inventory_bp.route("/<int:id>", methods=["GET"])
def get_part(id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"message": "Part not found"}), 404
    return inventory_schema.jsonify(part), 200


# UPDATE a part
@inventory_bp.route("/<int:id>", methods=["PUT"])
def update_part(id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"message": "Part not found"}), 404

    try:
        data = inventory_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    part.name = data["name"]
    part.price = data["price"]
    db.session.commit()
    return inventory_schema.jsonify(part), 200


# DELETE a part
@inventory_bp.route("/<int:id>", methods=["DELETE"])
def delete_part(id):
    part = db.session.get(Inventory, id)
    if not part:
        return jsonify({"message": "Part not found"}), 404

    db.session.delete(part)
    db.session.commit()
    return jsonify({"message": f"Part {id} deleted"}), 200
