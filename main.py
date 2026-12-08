"""Food Delivery Order Dispatcher - menu-driven console application.

Run this file with:  python main.py

The application stores pending orders in OrderQueue (see queue_structure.py),
which is a manually implemented First-In, First-Out queue. Orders leave the
queue in the same order they joined it.
"""

from order import (
    Order,
    ValidationError,
    validate_customer_name,
    validate_delivery_address,
    validate_food_description,
    validate_order_id,
)
from queue_structure import OrderQueue


BANNER = """==========================================
      FOOD DELIVERY ORDER DISPATCHER
==========================================
  Queue (FIFO) | Python 3 Console App
==========================================
"""

MENU = """------------------------------------------
1. Add New Order
2. Dispatch Next Order
3. Search Order
4. Display Pending Orders
5. View Total Pending Orders
6. Exit
------------------------------------------"""


class OperationCancelled(Exception):
    """Raised internally when the user types 'cancel' during data entry."""


class OrderDispatcherApp:
    """Console interface that drives the manual OrderQueue."""

    DIVIDER = "-" * 60

    def __init__(self):
        self.queue = OrderQueue()

    # ------------------------------------------------------------------
    # Small input / display helpers
    # ------------------------------------------------------------------
    def _section(self, title):
        """Print a heading so each operation's output is easy to follow."""
        print("\n" + self.DIVIDER)
        print(title)
        print(self.DIVIDER)

    @staticmethod
    def _fit(text, width):
        """Shorten text so a table column never breaks the layout."""
        text = str(text)
        if len(text) <= width:
            return text
        return text[: width - 2] + ".."

    def _prompt_text(self, prompt, validator):
        """Keep asking until the value passes its validator.

        Typing 'cancel' aborts the whole add-order operation.
        """
        while True:
            raw_value = input(prompt)
            if raw_value.strip().lower() == "cancel":
                raise OperationCancelled
            try:
                return validator(raw_value)
            except ValidationError as error:
                print("[ERROR] {0}".format(error))

    def _prompt_existing_or_new_id(self, prompt, reject_duplicates):
        """Prompt for an order ID; optionally reject IDs already in the queue."""
        while True:
            raw_value = input(prompt)
            if raw_value.strip().lower() == "cancel":
                raise OperationCancelled
            try:
                order_id = validate_order_id(raw_value)
            except ValidationError as error:
                print("[ERROR] {0}".format(error))
                continue

            if reject_duplicates:
                existing, position = self.queue.search(order_id)
                if existing is not None:
                    print(
                        "[ERROR] Order ID {0} already exists in the pending queue "
                        "(position {1}). Please use a unique ID.".format(
                            order_id, position
                        )
                    )
                    continue

            return order_id

    # ------------------------------------------------------------------
    # Menu operations
    # ------------------------------------------------------------------
    def add_order(self):
        """Operation 1: create an order and enqueue it at the rear."""
        self._section("ADD NEW ORDER")
        print("Tip: type 'cancel' at any prompt to return to the menu.\n")

        try:
            order_id = self._prompt_existing_or_new_id(
                "Enter Order ID: ", reject_duplicates=True
            )
            customer_name = self._prompt_text(
                "Enter Customer Name: ", validate_customer_name
            )
            food_description = self._prompt_text(
                "Enter Food / Order Description: ", validate_food_description
            )
            delivery_address = self._prompt_text(
                "Enter Delivery Address: ", validate_delivery_address
            )
        except OperationCancelled:
            print("\n[INFO] Add order cancelled. No order was queued.")
            return

        order = Order(
            order_id=order_id,
            customer_name=customer_name,
            food_description=food_description,
            delivery_address=delivery_address,
        )
        self.queue.enqueue(order)

        print("\n[SUCCESS] Order #{0} added to the queue.".format(order.order_id))
        print("Position in queue: {0} of {1}".format(self.queue.size, self.queue.size))
        print("Status: {0}".format(order.status))

    def dispatch_order(self):
        """Operation 2: dequeue the front order and mark it dispatched."""
        self._section("DISPATCH NEXT ORDER")

        if self.queue.is_empty():
            print("[INFO] There are no pending orders to dispatch.")
            print("       Add a new order first (menu option 1).")
            return

        order = self.queue.dequeue()
        order.mark_dispatched()

        print("[SUCCESS] Order dispatched to the next available rider.")
        print(order.details())
        print("\nRemaining pending orders: {0}".format(self.queue.size))

        if not self.queue.is_empty():
            next_order = self.queue.peek()
            print(
                "Next in line (front): #{0} - {1}".format(
                    next_order.order_id, next_order.customer_name
                )
            )
        else:
            print("The queue is now empty.")

    def search_order(self):
        """Operation 3: linear search for an order by its ID."""
        self._section("SEARCH ORDER")
        print("Tip: type 'cancel' to return to the menu.\n")

        try:
            order_id = self._prompt_existing_or_new_id(
                "Enter Order ID to search: ", reject_duplicates=False
            )
        except OperationCancelled:
            print("\n[INFO] Search cancelled. Returning to the main menu.")
            return

        order, position = self.queue.search(order_id)

        if order is None:
            print(
                "[NOT FOUND] No pending order with ID {0} exists in the queue.".format(
                    order_id
                )
            )
            return

        print(
            "[FOUND] Order #{0} is pending at position {1} of {2}.".format(
                order.order_id, position, self.queue.size
            )
        )
        print(order.details())

    def display_pending_orders(self):
        """Operation 4: traverse the queue from front to rear and print a table."""
        self._section("PENDING ORDERS (FIFO ORDER)")

        if self.queue.is_empty():
            print("[INFO] The pending order queue is empty.")
            return

        header = "{0:<4}{1:<9}{2:<19}{3:<26}{4:<24}{5:<10}".format(
            "Pos", "Order ID", "Customer", "Food / Order", "Delivery Address", "Status"
        )
        print(header)
        print("-" * len(header))

        for position, order in enumerate(self.queue.traverse(), start=1):
            print(
                "{0:<4}{1:<9}{2:<19}{3:<26}{4:<24}{5:<10}".format(
                    position,
                    order.order_id,
                    self._fit(order.customer_name, 18),
                    self._fit(order.food_description, 25),
                    self._fit(order.delivery_address, 23),
                    order.status,
                )
            )

        front = self.queue.peek()
        print("\nTotal pending orders: {0}".format(self.queue.size))
        print(
            "Next to dispatch (front): #{0} - {1}".format(
                front.order_id, front.customer_name
            )
        )

    def show_total_pending(self):
        """Operation 5: report the queue size and the front order (peek)."""
        self._section("TOTAL PENDING ORDERS")
        print("Pending orders in queue: {0}".format(self.queue.size))

        if self.queue.is_empty():
            print("[INFO] The queue is empty - there is no next order.")
            return

        next_order = self.queue.peek()
        print(
            "Next order to dispatch (front): #{0} - {1}".format(
                next_order.order_id, next_order.customer_name
            )
        )
        print("FIFO reminder: the order added first is always dispatched first.")

    # ------------------------------------------------------------------
    # Main menu loop
    # ------------------------------------------------------------------
    def run(self):
        """Show the menu repeatedly until the user chooses Exit."""
        print(BANNER)

        while True:
            print(MENU)
            try:
                choice = input("Enter your choice: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n[INFO] Input closed. Exiting the dispatcher.")
                return

            handlers = {
                "1": self.add_order,
                "2": self.dispatch_order,
                "3": self.search_order,
                "4": self.display_pending_orders,
                "5": self.show_total_pending,
            }

            if choice == "6":
                print(
                    "\nThank you for using the Food Delivery Order Dispatcher. "
                    "Goodbye!"
                )
                return

            handler = handlers.get(choice)
            if handler is None:
                print(
                    "[ERROR] '{0}' is not a valid choice. "
                    "Please enter a number from 1 to 6.".format(choice)
                )
                continue

            try:
                handler()
            except OperationCancelled:
                print("\n[INFO] Operation cancelled. Returning to the main menu.")
            except (EOFError, KeyboardInterrupt):
                print("\n[INFO] Input closed. Exiting the dispatcher.")
                return


def main():
    """Application entry point."""
    app = OrderDispatcherApp()
    app.run()


if __name__ == "__main__":
    main()
