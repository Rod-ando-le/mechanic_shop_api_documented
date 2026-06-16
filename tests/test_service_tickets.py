# tests/test_service_tickets.py
import unittest
from datetime import date

from app import create_app
from app.models import db, Customer, Mechanic, Inventory, ServiceTicket


class TestServiceTickets(unittest.TestCase):
    def setUp(self):
        self.app = create_app("TestingConfig")
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            # Seed a customer, two mechanics, a part, and one ticket
            customer = Customer(name="Cust", email="cust@x.com", password="p")
            mech1 = Mechanic(name="M1", email="m1@x.com", salary=1)
            mech2 = Mechanic(name="M2", email="m2@x.com", salary=1)
            part = Inventory(name="Part", price=5.0)
            db.session.add_all([customer, mech1, mech2, part])
            db.session.commit()
            ticket = ServiceTicket(
                VIN="VIN00000000000001",
                service_date=date(2026, 6, 14),
                service_desc="Seed",
                customer_id=customer.id,
            )
            db.session.add(ticket)
            db.session.commit()
        self.client = self.app.test_client()

    # ---- POST /service-tickets/ ----
    def test_create_ticket(self):
        resp = self.client.post(
            "/service-tickets/",
            json={"VIN": "NEWVIN00000000001", "service_date": "2026-06-15",
                  "service_desc": "Oil", "customer_id": 1},
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["VIN"], "NEWVIN00000000001")

    def test_create_ticket_bad_customer_negative(self):
        resp = self.client.post(
            "/service-tickets/",
            json={"VIN": "X", "service_date": "2026-06-15",
                  "service_desc": "Oil", "customer_id": 999},
        )
        self.assertEqual(resp.status_code, 404)

    # ---- GET /service-tickets/ ----
    def test_get_tickets(self):
        resp = self.client.get("/service-tickets/")
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.get_json(), list)

    # ---- PUT /service-tickets/<id>/edit (add/remove mechanics) ----
    def test_edit_ticket(self):
        resp = self.client.put(
            "/service-tickets/1/edit", json={"add_ids": [1, 2], "remove_ids": []}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()["mechanics"]), 2)
        # now remove one
        resp2 = self.client.put(
            "/service-tickets/1/edit", json={"add_ids": [], "remove_ids": [2]}
        )
        self.assertEqual(len(resp2.get_json()["mechanics"]), 1)

    # ---- PUT /service-tickets/<id>/assign-mechanic/<id> ----
    def test_assign_mechanic(self):
        resp = self.client.put("/service-tickets/1/assign-mechanic/1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()["mechanics"]), 1)

    def test_assign_mechanic_not_found_negative(self):
        resp = self.client.put("/service-tickets/1/assign-mechanic/999")
        self.assertEqual(resp.status_code, 404)

    # ---- PUT /service-tickets/<id>/remove-mechanic/<id> ----
    def test_remove_mechanic(self):
        self.client.put("/service-tickets/1/assign-mechanic/1")
        resp = self.client.put("/service-tickets/1/remove-mechanic/1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()["mechanics"]), 0)

    # ---- PUT /service-tickets/<id>/add-part/<id> ----
    def test_add_part(self):
        resp = self.client.put("/service-tickets/1/add-part/1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()["parts"]), 1)

    def test_add_part_not_found_negative(self):
        resp = self.client.put("/service-tickets/1/add-part/999")
        self.assertEqual(resp.status_code, 404)


if __name__ == "__main__":
    unittest.main()
