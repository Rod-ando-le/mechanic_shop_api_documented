# app/blueprints/service_ticket/schemas.py
from app.extensions import ma
from app.models import ServiceTicket
from app.blueprints.mechanic.schemas import MechanicSchema
from app.blueprints.inventory.schemas import InventorySchema


class ServiceTicketSchema(ma.SQLAlchemyAutoSchema):
    # Show assigned mechanics and parts in the response (output only)
    mechanics = ma.Nested(MechanicSchema, many=True, dump_only=True)
    parts = ma.Nested(InventorySchema, many=True, dump_only=True)

    class Meta:
        model = ServiceTicket
        include_fk = True  # include customer_id so it can be sent on create


service_ticket_schema = ServiceTicketSchema()
service_tickets_schema = ServiceTicketSchema(many=True)
