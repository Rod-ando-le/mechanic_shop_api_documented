# app/blueprints/customer/routes.py
from flask import request, jsonify
from marshmallow import ValidationError
from sqlalchemy import select

from app.blueprints.customer import customer_bp
from app.blueprints.customer.schemas import (
    customer_schema,
    customers_schema,
    login_schema,
)
from app.models import db, Customer, ServiceTicket
from app.extensions import limiter, cache
from app.utils.util import encode_token, token_required
# Reuse the service ticket schema to serialize "my tickets"
from app.blueprints.service_ticket.schemas import service_tickets_schema


# LOGIN: validate email + password, return a token
@customer_bp.route("/login", methods=["POST"])
def login():
    try:
        creds = login_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    customer = db.session.execute(
        select(Customer).where(Customer.email == creds["email"])
    ).scalars().first()

    if customer and customer.password == creds["password"]:
        token = encode_token(customer.id)
        return jsonify({"message": "Login successful", "token": token}), 200

    return jsonify({"message": "Invalid email or password"}), 401


# MY TICKETS: requires a Bearer token; returns this customer's tickets
@customer_bp.route("/my-tickets", methods=["GET"])
@token_required
def my_tickets(customer_id):
    tickets = db.session.execute(
        select(ServiceTicket).where(ServiceTicket.customer_id == int(customer_id))
    ).scalars().all()
    return service_tickets_schema.jsonify(tickets), 200


# CREATE a new customer (rate limited to prevent spam sign-ups)
@customer_bp.route("/", methods=["POST"])
@limiter.limit("5 per minute")
def create_customer():
    try:
        data = customer_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    new_customer = Customer(
        name=data["name"],
        email=data["email"],
        phone=data.get("phone"),
        password=data["password"],
    )
    db.session.add(new_customer)
    db.session.commit()
    return customer_schema.jsonify(new_customer), 201


# READ all customers (paginated). Example: /customers/?page=1&per_page=5
@customer_bp.route("/", methods=["GET"])
def get_customers():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    pagination = db.paginate(select(Customer), page=page, per_page=per_page)
    return customers_schema.jsonify(pagination.items), 200


# READ a single customer
@customer_bp.route("/<int:id>", methods=["GET"])
def get_customer(id):
    customer = db.session.get(Customer, id)
    if not customer:
        return jsonify({"message": "Customer not found"}), 404
    return customer_schema.jsonify(customer), 200


# UPDATE the logged-in customer (token required)
@customer_bp.route("/", methods=["PUT"])
@token_required
def update_customer(customer_id):
    customer = db.session.get(Customer, int(customer_id))
    if not customer:
        return jsonify({"message": "Customer not found"}), 404

    try:
        data = customer_schema.load(request.json)
    except ValidationError as err:
        return jsonify(err.messages), 400

    customer.name = data["name"]
    customer.email = data["email"]
    customer.phone = data.get("phone")
    customer.password = data["password"]
    db.session.commit()
    return customer_schema.jsonify(customer), 200


# DELETE the logged-in customer (token required)
@customer_bp.route("/", methods=["DELETE"])
@token_required
def delete_customer(customer_id):
    customer = db.session.get(Customer, int(customer_id))
    if not customer:
        return jsonify({"message": "Customer not found"}), 404

    db.session.delete(customer)
    db.session.commit()
    return jsonify({"message": f"Customer {customer_id} deleted"}), 200
