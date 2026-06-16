# app/__init__.py
from flask import Flask
from flask_swagger_ui import get_swaggerui_blueprint

from app.models import db
from app.extensions import ma, limiter, cache

# Import the blueprint objects from each resource package
from app.blueprints.customer import customer_bp
from app.blueprints.mechanic import mechanic_bp
from app.blueprints.service_ticket import service_ticket_bp
from app.blueprints.inventory import inventory_bp

# Swagger UI configuration
SWAGGER_URL = "/api/docs"            # where the docs are served
API_URL = "/static/swagger.yaml"     # where the swagger spec lives

swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={"app_name": "Mechanic Shop API"},
)


def create_app(config_name="DevelopmentConfig"):
    """Application Factory: builds and returns a configured Flask app."""
    app = Flask(__name__)
    app.config.from_object(f"config.{config_name}")

    # Initialize extensions
    db.init_app(app)
    ma.init_app(app)
    limiter.init_app(app)
    cache.init_app(app)

    # Register blueprints with their (plural) URL prefixes
    app.register_blueprint(customer_bp, url_prefix="/customers")
    app.register_blueprint(mechanic_bp, url_prefix="/mechanics")
    app.register_blueprint(service_ticket_bp, url_prefix="/service-tickets")
    app.register_blueprint(inventory_bp, url_prefix="/inventory")

    # Register the Swagger UI documentation at /api/docs
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

    # Create the database tables if they don't exist yet
    with app.app_context():
        db.create_all()

    return app
