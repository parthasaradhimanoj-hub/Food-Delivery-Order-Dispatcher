"""Automated test suite for the Food Delivery Order Dispatcher.

Run with:
    python -m unittest -v test_project.py

The tests cover the manual queue, the validation rules and the full
menu-driven application (by feeding scripted input and capturing output).
No external testing library is required.
"""

import contextlib
import io
import unittest
from unittest import mock

from main import OrderDispatcherApp
from order import (
    Order,
    ValidationError,
    validate_customer_name,
    validate_delivery_address,
    validate_food_description,
    validate_order_id,
)
from queue_structure import Node, OrderQueue


def make_order(
    order_id=101,
    customer_name="Aarav Sharma",
    food_description="Paneer Wrap",
    delivery_address="12 MG Road, Pune",
):
    """Create a valid Order quickly for tests."""
    return Order(order_id, customer_name, food_description, delivery_address)


def run_app(inputs):
    """Run the real application with scripted input.

    Returns (app, printed_output) so tests can inspect both the final queue
    state and what the user would have seen on screen.
    """
    answers = iter(inputs)

    def fake_input(prompt=""):
        try:
            return next(answers)
        except StopIteration:
            raise EOFError

    app = OrderDispatcherApp()
    output = io.StringIO()

    with mock.patch("builtins.input", side_effect=fake_input):
        with contextlib.redirect_stdout(output):
            app.run()

    return app, output.getvalue()


ADD_THREE_ORDERS = [
    "1", "101", "Aarav Sharma", "2x Paneer Wrap", "12 MG Road, Pune",
    "1", "102", "Diya Patel", "1x Chicken Biryani", "45 Park Street, Kolkata",
    "1", "103", "Rohan Mehta", "3x Veg Momos", "8 Lake View, Bengaluru",
]


class TestOrderQueue(unittest.TestCase):
    """Unit tests for the manually implemented FIFO queue."""

    def test_enqueue_increases_size_and_sets_front(self):
        queue = OrderQueue()
        self.assertTrue(queue.is_empty())

        queue.enqueue(make_order(101))
        queue.enqueue(make_order(102))

        self.assertEqual(queue.size, 2)
        self.assertEqual(len(queue), 2)
        self.assertFalse(queue.is_empty())
        self.assertEqual(queue.peek().order_id, 101)

    def test_dequeue_returns_orders_in_fifo_order(self):
        queue = OrderQueue()
        for order_id in (101, 102, 103):
            queue.enqueue(make_order(order_id))

        dispatched = [queue.dequeue().order_id for _ in range(3)]

        self.assertEqual(dispatched, [101, 102, 103])
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size, 0)

    def test_peek_does_not_remove_the_front_order(self):
        queue = OrderQueue()
        queue.enqueue(make_order(101))
        queue.enqueue(make_order(102))

        first_peek = queue.peek()
        second_peek = queue.peek()

        self.assertIs(first_peek, second_peek)
        self.assertEqual(queue.size, 2)

    def test_dequeue_on_empty_queue_raises_index_error(self):
        queue = OrderQueue()
        with self.assertRaises(IndexError):
            queue.dequeue()

    def test_peek_on_empty_queue_raises_index_error(self):
        queue = OrderQueue()
        with self.assertRaises(IndexError):
            queue.peek()

    def test_queue_can_be_reused_after_becoming_empty(self):
        queue = OrderQueue()
        queue.enqueue(make_order(101))
        queue.dequeue()

        queue.enqueue(make_order(202))

        self.assertEqual(queue.size, 1)
        self.assertEqual(queue.peek().order_id, 202)
        self.assertEqual(queue.dequeue().order_id, 202)

    def test_interleaved_enqueue_dequeue_keeps_fifo_order(self):
        queue = OrderQueue()
        queue.enqueue(make_order(101))
        queue.enqueue(make_order(102))

        self.assertEqual(queue.dequeue().order_id, 101)

        queue.enqueue(make_order(103))

        self.assertEqual(queue.dequeue().order_id, 102)
        self.assertEqual(queue.dequeue().order_id, 103)

    def test_traverse_returns_orders_without_removing_them(self):
        queue = OrderQueue()
        for order_id in (101, 102, 103):
            queue.enqueue(make_order(order_id))

        snapshot = queue.traverse()

        self.assertEqual([order.order_id for order in snapshot], [101, 102, 103])
        self.assertEqual(queue.size, 3)

    def test_search_returns_order_and_one_based_position(self):
        queue = OrderQueue()
        for order_id in (101, 102, 103):
            queue.enqueue(make_order(order_id))

        order, position = queue.search(102)

        self.assertIsNotNone(order)
        self.assertEqual(order.order_id, 102)
        self.assertEqual(position, 2)

    def test_search_position_updates_after_dispatch(self):
        queue = OrderQueue()
        queue.enqueue(make_order(101))
        queue.enqueue(make_order(102))
        queue.dequeue()

        order, position = queue.search(102)

        self.assertIsNotNone(order)
        self.assertEqual(position, 1)

    def test_search_for_missing_order_returns_none_and_minus_one(self):
        queue = OrderQueue()
        queue.enqueue(make_order(101))

        order, position = queue.search(999)

        self.assertIsNone(order)
        self.assertEqual(position, -1)

    def test_node_stores_order_and_next_pointer(self):
        first = make_order(101)
        node = Node(first)

        self.assertIs(node.order, first)
        self.assertIsNone(node.next)


class TestValidation(unittest.TestCase):
    """Unit tests for the field-validation rules."""

    def test_valid_order_ids_are_accepted(self):
        self.assertEqual(validate_order_id("101"), 101)
        self.assertEqual(validate_order_id(" 42 "), 42)

    def test_invalid_order_ids_are_rejected(self):
        for bad_value in ("", "abc", "0", "-5", "1.5", "+7", "10 20"):
            with self.subTest(value=bad_value):
                with self.assertRaises(ValidationError):
                    validate_order_id(bad_value)

    def test_valid_customer_names_are_accepted(self):
        for name in ("Aarav Sharma", "O'Brien", "Mary-Jane D."):
            with self.subTest(name=name):
                self.assertEqual(validate_customer_name(name), name.strip())

    def test_invalid_customer_names_are_rejected(self):
        for bad_name in ("", "A", "R2D2", "123", "!@#$"):
            with self.subTest(name=bad_name):
                with self.assertRaises(ValidationError):
                    validate_customer_name(bad_name)

    def test_food_description_and_address_are_validated(self):
        with self.assertRaises(ValidationError):
            validate_food_description("")
        with self.assertRaises(ValidationError):
            validate_food_description("!!")
        with self.assertRaises(ValidationError):
            validate_delivery_address("Hi")

        self.assertEqual(validate_food_description("Paneer Wrap"), "Paneer Wrap")
        self.assertEqual(validate_delivery_address("12 MG Road, Pune"), "12 MG Road, Pune")

    def test_order_starts_pending_and_can_be_dispatched(self):
        order = make_order(101)

        self.assertTrue(order.is_pending())
        self.assertEqual(order.status, Order.PENDING)

        order.mark_dispatched()

        self.assertFalse(order.is_pending())
        self.assertEqual(order.status, Order.DISPATCHED)


class TestApplication(unittest.TestCase):
    """Integration tests that drive the real menu-driven application."""

    def test_add_order_through_menu(self):
        app, output = run_app([
            "1", "101", "Aarav Sharma", "2x Paneer Wrap", "12 MG Road, Pune", "6",
        ])

        self.assertEqual(app.queue.size, 1)
        self.assertEqual(app.queue.peek().order_id, 101)
        self.assertIn("[SUCCESS] Order #101 added to the queue.", output)
        self.assertIn("Position in queue: 1 of 1", output)

    def test_display_pending_orders_shows_all_rows_in_fifo_order(self):
        app, output = run_app(ADD_THREE_ORDERS + ["4", "6"])

        self.assertEqual(app.queue.size, 3)
        self.assertIn("PENDING ORDERS (FIFO ORDER)", output)
        self.assertIn("Aarav Sharma", output)
        self.assertIn("Diya Patel", output)
        self.assertIn("Rohan Mehta", output)
        self.assertIn("Total pending orders: 3", output)
        self.assertIn("Next to dispatch (front): #101", output)
        self.assertLess(output.index("Aarav Sharma"), output.index("Diya Patel"))

    def test_dispatch_orders_in_fifo_order_and_updates_status(self):
        app, output = run_app(ADD_THREE_ORDERS + ["2", "2", "2", "6"])

        self.assertTrue(app.queue.is_empty())
        self.assertEqual(output.count("[SUCCESS] Order dispatched"), 3)
        self.assertLess(output.index("Order ID : 101"), output.index("Order ID : 102"))
        self.assertLess(output.index("Order ID : 102"), output.index("Order ID : 103"))
        self.assertIn("Status   : Dispatched", output)
        self.assertIn("The queue is now empty.", output)

    def test_dispatch_from_empty_queue_is_handled(self):
        app, output = run_app(["2", "4", "5", "6"])

        self.assertTrue(app.queue.is_empty())
        self.assertIn("[INFO] There are no pending orders to dispatch.", output)
        self.assertIn("[INFO] The pending order queue is empty.", output)
        self.assertIn("[INFO] The queue is empty - there is no next order.", output)

    def test_search_finds_existing_order_and_reports_position(self):
        app, output = run_app(ADD_THREE_ORDERS + ["3", "102", "6"])

        self.assertIn("[FOUND] Order #102 is pending at position 2 of 3.", output)
        self.assertIn("Chicken Biryani", output)
        self.assertEqual(app.queue.size, 3)

    def test_search_reports_missing_order(self):
        app, output = run_app(ADD_THREE_ORDERS + ["3", "999", "6"])

        self.assertIn("[NOT FOUND] No pending order with ID 999", output)
        self.assertEqual(app.queue.size, 3)

    def test_duplicate_order_id_is_rejected(self):
        app, output = run_app([
            "1", "101", "Aarav Sharma", "Paneer Wrap", "12 MG Road, Pune",
            "1", "101", "cancel", "6",
        ])

        self.assertEqual(app.queue.size, 1)
        self.assertIn("Order ID 101 already exists", output)
        self.assertIn("[INFO] Add order cancelled. No order was queued.", output)

    def test_invalid_menu_choices_are_rejected_then_exit_works(self):
        app, output = run_app(["abc", "0", "9", "", "6"])

        self.assertEqual(output.count("is not a valid choice"), 4)
        self.assertIn("Thank you for using the Food Delivery Order Dispatcher.", output)

    def test_invalid_order_id_is_rejected_then_reprompted(self):
        app, output = run_app([
            "1", "abc", "0", "101", "Aarav Sharma", "Paneer Wrap",
            "12 MG Road, Pune", "6",
        ])

        self.assertEqual(app.queue.size, 1)
        self.assertIn("Order ID must be a whole number", output)
        self.assertIn("Order ID must be between 1 and 999999", output)
        self.assertIn("[SUCCESS] Order #101 added", output)

    def test_blank_customer_name_is_rejected_then_reprompted(self):
        app, output = run_app([
            "1", "101", "", "Aarav Sharma", "Paneer Wrap",
            "12 MG Road, Pune", "6",
        ])

        self.assertEqual(app.queue.peek().customer_name, "Aarav Sharma")
        self.assertIn("Customer name cannot be empty.", output)

    def test_blank_food_and_address_are_rejected(self):
        app, output = run_app([
            "1", "101", "Aarav Sharma", "", "Paneer Wrap",
            "", "12 MG Road, Pune", "6",
        ])

        self.assertEqual(app.queue.peek().food_description, "Paneer Wrap")
        self.assertIn("Food / order description cannot be empty.", output)
        self.assertIn("Delivery address cannot be empty.", output)

    def test_cancel_aborts_add_order_without_side_effects(self):
        app, output = run_app(["1", "cancel", "6"])

        self.assertTrue(app.queue.is_empty())
        self.assertIn("[INFO] Add order cancelled. No order was queued.", output)

    def test_total_pending_reports_count_and_front_order(self):
        app, output = run_app(ADD_THREE_ORDERS + ["5", "6"])

        self.assertIn("Pending orders in queue: 3", output)
        self.assertIn("Next order to dispatch (front): #101 - Aarav Sharma", output)
        self.assertIn("FIFO reminder", output)

    def test_end_of_input_exits_without_crashing(self):
        app, output = run_app([])

        self.assertTrue(app.queue.is_empty())
        self.assertIn("[INFO] Input closed. Exiting the dispatcher.", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
