# app/blueprints/customer/schemas.py
from marshmallow import fields

from app.extensions import ma
from app.models import Customer


class CustomerSchema(ma.SQLAlchemyAutoSchema):
    # password is accepted on input (load) but never returned (dump)
    password = fields.String(load_only=True, required=True)

    class Meta:
        model = Customer


customer_schema = CustomerSchema()
customers_schema = CustomerSchema(many=True)

# Only email + password, used to validate the login request
login_schema = CustomerSchema(only=("email", "password"))
