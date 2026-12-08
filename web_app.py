"""Flask web frontend for the Food Delivery Order Dispatcher.

Run with:
    python web_app.py

This web application reuses the exact same manual OrderQueue (queue_structure.py)
and Order / validation rules (order.py) as the console application in main.py.
"""

import threading

from flask import Flask, jsonify, render_template, request

from order import Order, ValidationError, validate_order_id
from queue_structure import OrderQueue


def serialize_order(order, position=None):
    """Convert an Order instance into a JSON-serializable dictionary."""
    data = {
        "order_id": order.order_id,
        "customer_name": order.customer_name,
        "food_description": order.food_description,
        "delivery_address": order.delivery_address,
        "status": order.status,
        "placed_at": order.placed_at.strftime("%d-%b-%Y %H:%M:%S"),
    }
    if position is not None:
        data["position"] = position
    return data


def create_app():
    """Application factory so tests and CLI runners get isolated instances."""
    app = Flask(__name__)
    queue = OrderQueue()
    dispatched_history = []
    lock = threading.Lock()

    def build_state_payload():
        pending = [
            serialize_order(order, position=index)
            for index, order in enumerate(queue.traverse(), start=1)
        ]
        next_order = serialize_order(queue.peek(), position=1) if not queue.is_empty() else None
        dispatched = [serialize_order(order) for order in reversed(dispatched_history)]
        return {
            "pending": pending,
            "dispatched": dispatched,
            "total_pending": queue.size,
            "total_dispatched": len(dispatched_history),
            "next_order": next_order,
        }

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/queue")
    def get_queue():
        with lock:
            return jsonify(build_state_payload())

    @app.post("/api/orders")
    def add_order():
        payload = request.get_json(silent=True) or {}
        raw_id = payload.get("order_id", "")
        raw_name = payload.get("customer_name", "")
        raw_food = payload.get("food_description", "")
        raw_address = payload.get("delivery_address", "")

        try:
            order_id = validate_order_id(raw_id)
        except ValidationError as error:
            return jsonify({"error": str(error), "field": "order_id"}), 400

        with lock:
            existing, position = queue.search(order_id)
            if existing is not None:
                return (
                    jsonify(
                        {
                            "error": (
                                "Order ID {0} already exists in the pending queue "
                                "(position {1}). Please use a unique ID."
                            ).format(order_id, position),
                            "field": "order_id",
                        }
                    ),
                    409,
                )

            try:
                order = Order(
                    order_id=order_id,
                    customer_name=raw_name,
                    food_description=raw_food,
                    delivery_address=raw_address,
                )
            except ValidationError as error:
                return jsonify({"error": str(error)}), 400

            queue.enqueue(order)
            position = queue.size
            state = build_state_payload()

        return (
            jsonify(
                {
                    "message": "Order #{0} added to the queue at position {1}.".format(
                        order.order_id, position
                    ),
                    "order": serialize_order(order, position=position),
                    "state": state,
                }
            ),
            201,
        )

    @app.post("/api/dispatch")
    def dispatch_order():
        with lock:
            if queue.is_empty():
                return (
                    jsonify(
                        {
                            "error": "There are no pending orders to dispatch.",
                            "state": build_state_payload(),
                        }
                    ),
                    409,
                )

            order = queue.dequeue()
            order.mark_dispatched()
            dispatched_history.append(order)
            state = build_state_payload()

        return jsonify(
            {
                "message": "Order #{0} dispatched to the next available rider.".format(
                    order.order_id
                ),
                "order": serialize_order(order),
                "state": state,
            }
        )

    @app.get("/api/orders/search")
    def search_order():
        raw_id = request.args.get("order_id", "")
        try:
            order_id = validate_order_id(raw_id)
        except ValidationError as error:
            return jsonify({"found": False, "error": str(error)}), 400

        with lock:
            order, position = queue.search(order_id)
            total = queue.size

        if order is None:
            return (
                jsonify(
                    {
                        "found": False,
                        "error": "No pending order with ID {0} exists in the queue.".format(
                            order_id
                        ),
                    }
                ),
                404,
            )

        return jsonify(
            {
                "found": True,
                "message": "Order #{0} is pending at position {1} of {2}.".format(
                    order.order_id, position, total
                ),
                "order": serialize_order(order, position=position),
                "total_pending": total,
            }
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
