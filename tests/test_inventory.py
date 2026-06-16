# tests/test_inventory.py
import unittest

from app import create_app
from app.models import db, Inventory


class TestInventory(unittest.TestCase):
    def setUp(self):
        self.app = create_app("TestingConfig")
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            part = Inventory(name="Seed Part", price=9.99)
            db.session.add(part)
            db.session.commit()
        self.client = self.app.test_client()

    # ---- POST /inventory/ ----
    def test_create_part(self):
        resp = self.client.post(
            "/inventory/", json={"name": "Brake Pad", "price": 29.99}
        )
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["name"], "Brake Pad")

    def test_create_part_missing_price_negative(self):
        resp = self.client.post("/inventory/", json={"name": "NoPrice"})
        self.assertEqual(resp.status_code, 400)

    # ---- GET /inventory/ ----
    def test_get_parts(self):
        resp = self.client.get("/inventory/")
        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.get_json(), list)

    # ---- GET /inventory/<id> ----
    def test_get_part(self):
        resp = self.client.get("/inventory/1")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["id"], 1)

    def test_get_part_not_found_negative(self):
        resp = self.client.get("/inventory/999")
        self.assertEqual(resp.status_code, 404)

    # ---- PUT /inventory/<id> ----
    def test_update_part(self):
        resp = self.client.put(
            "/inventory/1", json={"name": "Updated Part", "price": 15.0}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["name"], "Updated Part")

    # ---- DELETE /inventory/<id> ----
    def test_delete_part(self):
        resp = self.client.delete("/inventory/1")
        self.assertEqual(resp.status_code, 200)


if __name__ == "__main__":
    unittest.main()
