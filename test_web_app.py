"""Automated tests for the Flask web frontend (web_app.py).

Run with:
    python -m unittest -v test_web_app.py
"""

import unittest

from web_app import create_app


SAMPLE_ORDERS = [
    {
        "order_id": "101",
        "customer_name": "Aarav Sharma",
        "food_description": "2x Paneer Wrap, 1x Masala Chai",
        "delivery_address": "12 MG Road, Pune",
    },
    {
        "order_id": "102",
        "customer_name": "Diya Patel",
        "food_description": "1x Chicken Biryani",
        "delivery_address": "45 Park Street, Kolkata",
    },
    {
        "order_id": "103",
        "customer_name": "Rohan Mehta",
        "food_description": "3x Veg Momos",
        "delivery_address": "8 Lake View, Bengaluru",
    },
]


class TestWebApp(unittest.TestCase):
    """Integration tests for the Flask routes backed by OrderQueue."""

    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_index_page_and_static_assets_render(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Food Delivery Order Dispatcher", html)
        self.assertIn("Live Linked-Queue Structure", html)

        css_res = self.client.get("/static/styles.css")
        js_res = self.client.get("/static/app.js")
        self.assertEqual(css_res.status_code, 200)
        self.assertEqual(js_res.status_code, 200)
        css_res.close()
        js_res.close()

    def test_initial_queue_state_is_empty(self):
        response = self.client.get("/api/queue")
        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["total_pending"], 0)
        self.assertEqual(data["total_dispatched"], 0)
        self.assertEqual(data["pending"], [])
        self.assertEqual(data["dispatched"], [])
        self.assertIsNone(data["next_order"])

    def test_add_orders_and_enforce_fifo_order(self):
        for index, order in enumerate(SAMPLE_ORDERS, start=1):
            res = self.client.post("/api/orders", json=order)
            self.assertEqual(res.status_code, 201)
            payload = res.get_json()
            self.assertEqual(payload["order"]["position"], index)
            self.assertEqual(payload["order"]["status"], "Pending")

        state = self.client.get("/api/queue").get_json()
        self.assertEqual(state["total_pending"], 3)
        self.assertEqual(
            [item["order_id"] for item in state["pending"]],
            [101, 102, 103],
        )
        self.assertEqual(state["next_order"]["order_id"], 101)

    def test_duplicate_order_id_returns_conflict(self):
        self.client.post("/api/orders", json=SAMPLE_ORDERS[0])
        res = self.client.post("/api/orders", json=SAMPLE_ORDERS[0])
        data = res.get_json()

        self.assertEqual(res.status_code, 409)
        self.assertIn("already exists", data["error"])

    def test_invalid_order_fields_return_bad_request(self):
        bad_id = self.client.post(
            "/api/orders",
            json={
                "order_id": "abc",
                "customer_name": "Aarav Sharma",
                "food_description": "Paneer Wrap",
                "delivery_address": "12 MG Road, Pune",
            },
        )
        self.assertEqual(bad_id.status_code, 400)
        self.assertIn("digits only", bad_id.get_json()["error"])

        bad_name = self.client.post(
            "/api/orders",
            json={
                "order_id": "101",
                "customer_name": "R2D2",
                "food_description": "Paneer Wrap",
                "delivery_address": "12 MG Road, Pune",
            },
        )
        self.assertEqual(bad_name.status_code, 400)
        self.assertIn("Customer name", bad_name.get_json()["error"])

    def test_dispatch_dequeues_in_fifo_order_and_updates_history(self):
        for order in SAMPLE_ORDERS:
            self.client.post("/api/orders", json=order)

        dispatched_ids = []
        for expected_id in (101, 102, 103):
            res = self.client.post("/api/dispatch")
            self.assertEqual(res.status_code, 200)
            payload = res.get_json()
            self.assertEqual(payload["order"]["order_id"], expected_id)
            self.assertEqual(payload["order"]["status"], "Dispatched")
            dispatched_ids.append(payload["order"]["order_id"])

        self.assertEqual(dispatched_ids, [101, 102, 103])

        state = self.client.get("/api/queue").get_json()
        self.assertEqual(state["total_pending"], 0)
        self.assertEqual(state["total_dispatched"], 3)
        self.assertEqual(
            [item["order_id"] for item in state["dispatched"]],
            [103, 102, 101],
        )

    def test_dispatch_on_empty_queue_returns_conflict(self):
        res = self.client.post("/api/dispatch")
        data = res.get_json()

        self.assertEqual(res.status_code, 409)
        self.assertIn("no pending orders", data["error"])

    def test_search_order_reports_position_and_updates_after_dispatch(self):
        for order in SAMPLE_ORDERS:
            self.client.post("/api/orders", json=order)

        found = self.client.get("/api/orders/search?order_id=102")
        self.assertEqual(found.status_code, 200)
        self.assertEqual(found.get_json()["order"]["position"], 2)

        self.client.post("/api/dispatch")

        shifted = self.client.get("/api/orders/search?order_id=102")
        self.assertEqual(shifted.status_code, 200)
        self.assertEqual(shifted.get_json()["order"]["position"], 1)

        missing = self.client.get("/api/orders/search?order_id=999")
        self.assertEqual(missing.status_code, 404)
        self.assertFalse(missing.get_json()["found"])

        invalid = self.client.get("/api/orders/search?order_id=abc")
        self.assertEqual(invalid.status_code, 400)
        self.assertFalse(invalid.get_json()["found"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
