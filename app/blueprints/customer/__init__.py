# app/blueprints/customer/__init__.py
from flask import Blueprint

customer_bp = Blueprint("customer", __name__)

# Import routes AFTER the blueprint is created so the routes attach to it
from app.blueprints.customer import routes  # noqa: E402,F401
