# tests/test_mechanics.py
import unittest

from app import create_app
from app.models import db, Mechanic


class TestMechanics(unittest.TestCase):
    def setUp(self):
        self.app = create_app("TestingConfig")
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            mechanic = Mechanic(
                name="Seed Mech", email="mech@x.com", phone="000", salary=40000
            )
            db.session.add(mechanic)
            db.session.commit()
        self.client = self.app.test_client()

    # ---- POST /mechanics/ ----
    def test_create_mechanic(self):
        resp = self.client.post(
            "/mechanics/",
            json={"name": "Carlos", "email": "c@x.com", "phone": "1", "salary": 48000},
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["name"], "Carlos")

    def test_create_mechanic_missing_field_negative(self):
        # missing email -> 400
        resp = self.client.post("/mechanics/", json={"name": "NoEmail"})
        self.assertEqual(resp.status_code, 400)

    # ---- GET /mechanics/ ----
    def test_get_mechanics(self):
        resp = self.client.get("/mechanics/")
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.get_json(), list)

    # ---- GET /mechanics/popular ----
    def test_popular_mechanics(self):
        resp = self.client.get("/mechanics/popular")
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.get_json(), list)

    # ---- PUT /mechanics/<id> ----
    def test_update_mechanic(self):
        resp = self.client.put(
            "/mechanics/1",
            json={"name": "Updated", "email": "mech@x.com", "phone": "9", "salary": 50000},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["name"], "Updated")

    def test_update_mechanic_not_found_negative(self):
        resp = self.client.put(
            "/mechanics/999",
            json={"name": "X", "email": "x@x.com", "salary": 1},
        )
        self.assertEqual(resp.status_code, 404)

    # ---- DELETE /mechanics/<id> ----
    def test_delete_mechanic(self):
        resp = self.client.delete("/mechanics/1")
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
