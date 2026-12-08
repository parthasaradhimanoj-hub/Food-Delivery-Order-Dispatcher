"""Order model and input-validation helpers.

This module keeps a food-delivery order's data (and the rules that decide
whether that data is valid) separate from the queue and the menu interface.
Keeping it separate makes both the OrderQueue and the console application
easier to read, test and explain.
"""

from datetime import datetime


class ValidationError(ValueError):
    """Raised when the user supplies a value that breaks a field rule."""


MIN_ORDER_ID = 1
MAX_ORDER_ID = 999999

MIN_NAME_LENGTH = 2
MAX_NAME_LENGTH = 50
MIN_FOOD_LENGTH = 3
MAX_FOOD_LENGTH = 120
MIN_ADDRESS_LENGTH = 5
MAX_ADDRESS_LENGTH = 120


def validate_order_id(raw_value):
    """Return a valid positive integer order ID, or raise ValidationError.

    Only plain digits are accepted. That deliberately rejects values such as
    "1.5", "-7", "+7" and "10 20" instead of silently converting them.
    """
    text = str(raw_value).strip()

    if not text:
        raise ValidationError("Order ID cannot be empty.")
    if not text.isdigit():
        raise ValidationError("Order ID must be a whole number (digits only).")

    order_id = int(text)
    if order_id < MIN_ORDER_ID or order_id > MAX_ORDER_ID:
        raise ValidationError(
            "Order ID must be between {0} and {1}.".format(MIN_ORDER_ID, MAX_ORDER_ID)
        )
    return order_id


def validate_text(raw_value, field_name, min_length, max_length):
    """Validate a free-text field and return the trimmed value.

    A field must be non-empty, within the allowed length and contain at least
    one letter. The letter check catches accidental entries such as "!!!".
    """
    text = str(raw_value).strip()

    if not text:
        raise ValidationError("{0} cannot be empty.".format(field_name))
    if len(text) < min_length:
        raise ValidationError(
            "{0} must be at least {1} characters long.".format(field_name, min_length)
        )
    if len(text) > max_length:
        raise ValidationError(
            "{0} cannot be longer than {1} characters.".format(field_name, max_length)
        )
    if not any(character.isalpha() for character in text):
        raise ValidationError("{0} must contain at least one letter.".format(field_name))

    return text


def validate_customer_name(raw_value):
    """Validate a customer name using letters, spaces and common punctuation."""
    name = validate_text(
        raw_value, "Customer name", MIN_NAME_LENGTH, MAX_NAME_LENGTH
    )

    allowed_punctuation = {" ", "'", "-", "."}
    if not name[0].isalpha():
        raise ValidationError("Customer name must start with a letter.")
    if any(not (character.isalpha() or character in allowed_punctuation) for character in name):
        raise ValidationError(
            "Customer name may contain only letters, spaces, apostrophes, "
            "hyphens and dots."
        )
    return name


def validate_food_description(raw_value):
    """Validate the food / order description."""
    return validate_text(
        raw_value, "Food / order description", MIN_FOOD_LENGTH, MAX_FOOD_LENGTH
    )


def validate_delivery_address(raw_value):
    """Validate the delivery address."""
    return validate_text(
        raw_value, "Delivery address", MIN_ADDRESS_LENGTH, MAX_ADDRESS_LENGTH
    )


class Order:
    """A single food-delivery order.

    An order starts with the status "Pending" and changes to "Dispatched"
    exactly once, when it is removed from the front of the queue.
    """

    PENDING = "Pending"
    DISPATCHED = "Dispatched"

    def __init__(
        self,
        order_id,
        customer_name,
        food_description,
        delivery_address,
        status=PENDING,
    ):
        # Validating here means an Order object can never hold invalid data,
        # even when it is created directly in a test.
        self.order_id = validate_order_id(order_id)
        self.customer_name = validate_customer_name(customer_name)
        self.food_description = validate_food_description(food_description)
        self.delivery_address = validate_delivery_address(delivery_address)
        self.status = status
        self.placed_at = datetime.now()

    def mark_dispatched(self):
        """Update the order status after it leaves the queue."""
        self.status = self.DISPATCHED

    def is_pending(self):
        """Return True while the order is still waiting in the queue."""
        return self.status == self.PENDING

    def details(self, indent="  "):
        """Return the order's details as an indented multi-line string."""
        placed = self.placed_at.strftime("%d-%b-%Y %H:%M:%S")
        return "\n".join(
            [
                "{0}Order ID : {1}".format(indent, self.order_id),
                "{0}Customer : {1}".format(indent, self.customer_name),
                "{0}Food     : {1}".format(indent, self.food_description),
                "{0}Address  : {1}".format(indent, self.delivery_address),
                "{0}Status   : {1}".format(indent, self.status),
                "{0}Placed   : {1}".format(indent, placed),
            ]
        )

    def __str__(self):
        return "Order #{0} | {1} | {2} | {3}".format(
            self.order_id,
            self.customer_name,
            self.food_description,
            self.status,
        )

    def __repr__(self):
        return "Order(order_id={0!r}, status={1!r})".format(
            self.order_id, self.status
        )
