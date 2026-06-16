# app/blueprints/mechanic/routes.py
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select

from app.blueprints.mechanic import mechanic_bp
from app.blueprints.mechanic.schemas import mechanic_schema, mechanics_schema
from app.models import db, Mechanic
from app.extensions import cache


# CREATE a new mechanic
@mechanic_bp.route("/", methods=["POST"])
def create_mechanic():
    try:
        data = mechanic_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    new_mechanic = Mechanic(
        name=data["name"],
        email=data["email"],
        phone=data.get("phone"),
        salary=data.get("salary"),
    )
    db.session.add(new_mechanic)
    db.session.commit()
    return mechanic_schema.jsonify(new_mechanic), 201


# READ all mechanics (cached for 30 seconds)
@mechanic_bp.route("/", methods=["GET"])
@cache.cached(timeout=30)
def get_mechanics():
    mechanics = db.session.execute(select(Mechanic)).scalars().all()
    return mechanics_schema.jsonify(mechanics), 200


# READ mechanics ordered by who has worked on the most tickets
@mechanic_bp.route("/popular", methods=["GET"])
def popular_mechanics():
    mechanics = db.session.execute(select(Mechanic)).scalars().all()
    # Sort by number of tickets, most first
    mechanics.sort(key=lambda mechanic: len(mechanic.service_tickets), reverse=True)
    return mechanics_schema.jsonify(mechanics), 200


# UPDATE a mechanic
@mechanic_bp.route("/<int:id>", methods=["PUT"])
def update_mechanic(id):
    mechanic = db.session.get(Mechanic, id)
    if not mechanic:
        return jsonify({"message": "Mechanic not found"}), 404

    try:
        data = mechanic_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    mechanic.name = data["name"]
    mechanic.email = data["email"]
    mechanic.phone = data.get("phone")
    mechanic.salary = data.get("salary")
    db.session.commit()
    return mechanic_schema.jsonify(mechanic), 200


# DELETE a mechanic
@mechanic_bp.route("/<int:id>", methods=["DELETE"])
def delete_mechanic(id):
    mechanic = db.session.get(Mechanic, id)
    if not mechanic:
        return jsonify({"message": "Mechanic not found"}), 404

    db.session.delete(mechanic)
    db.session.commit()
    return jsonify({"message": f"Mechanic {id} deleted"}), 200
