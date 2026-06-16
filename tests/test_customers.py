# tests/test_customers.py
import unittest

from app import create_app
from app.models import db, Customer, ServiceTicket
from datetime import date


class TestCustomers(unittest.TestCase):
    def setUp(self):
        self.app = create_app("TestingConfig")
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            # Seed a customer we can log in with
            customer = Customer(
                name="Seed User", email="seed@x.com", phone="000", password="seedpass"
            )
            db.session.add(customer)
            db.session.commit()
            # Give that customer a ticket (for the my-tickets test)
            ticket = ServiceTicket(
                VIN="SEEDVIN0000000001",
                service_date=date(2026, 6, 14),
                service_desc="Seed ticket",
                customer_id=customer.id,
            )
            db.session.add(ticket)
            db.session.commit()
        self.client = self.app.test_client()

    def get_token(self):
        resp = self.client.post(
            "/customers/login", json={"email": "seed@x.com", "password": "seedpass"}
        )
        return resp.get_json()["token"]

    # ---- POST /customers/ ----
    def test_create_customer(self):
        resp = self.client.post(
            "/customers/",
            json={"name": "Ana", "email": "ana@x.com", "phone": "1", "password": "p"},
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["email"], "ana@x.com")
        # password must NOT be returned
        self.assertNotIn("password", resp.get_json())

    def test_create_customer_missing_field_negative(self):
        # missing password -> 400
        resp = self.client.post(
            "/customers/", json={"name": "NoPass", "email": "np@x.com"}
        )
        self.assertEqual(resp.status_code, 400)

    # ---- POST /customers/login ----
    def test_login(self):
        resp = self.client.post(
            "/customers/login", json={"email": "seed@x.com", "password": "seedpass"}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn("token", resp.get_json())

    def test_login_wrong_password_negative(self):
        resp = self.client.post(
            "/customers/login", json={"email": "seed@x.com", "password": "WRONG"}
        )
        self.assertEqual(resp.status_code, 401)

    # ---- GET /customers/ (paginated) ----
    def test_get_customers(self):
        resp = self.client.get("/customers/")
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.get_json(), list)

    # ---- GET /customers/<id> ----
    def test_get_customer(self):
        resp = self.client.get("/customers/1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["id"], 1)

    def test_get_customer_not_found_negative(self):
        resp = self.client.get("/customers/999")
        self.assertEqual(resp.status_code, 404)

    # ---- GET /customers/my-tickets (token) ----
    def test_my_tickets_with_token(self):
        token = self.get_token()
        resp = self.client.get(
            "/customers/my-tickets", headers={"Authorization": f"Bearer {token}"}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()), 1)

    def test_my_tickets_no_token_negative(self):
        resp = self.client.get("/customers/my-tickets")
        self.assertEqual(resp.status_code, 401)

    # ---- PUT /customers/ (token) ----
    def test_update_customer(self):
        token = self.get_token()
        resp = self.client.put(
            "/customers/",
            headers={"Authorization": f"Bearer {token}"},
            json={"name": "Seed Updated", "email": "seed@x.com",
                  "phone": "111", "password": "seedpass"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["name"], "Seed Updated")

    # ---- DELETE /customers/ (token) ----
    def test_delete_customer(self):
        token = self.get_token()
        resp = self.client.delete(
            "/customers/", headers={"Authorization": f"Bearer {token}"}
        )
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
