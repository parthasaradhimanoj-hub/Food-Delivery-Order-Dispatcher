"""A manually implemented FIFO queue built from linked nodes.

The queue is written from scratch instead of using queue.Queue or
collections.deque, because this project is about demonstrating how a queue
works internally.

Structure:

    front (head)                                        rear (tail)
        |                                                   |
        v                                                   v
    +---------+      +---------+      +---------+
    | Order101| ---> | Order102| ---> | Order103| ---> None
    +---------+      +---------+      +---------+

Enqueue adds a node after the rear. Dequeue removes the node at the front.
Both operations run in O(1) time because the queue keeps a direct pointer to
the rear as well as the front.
"""


class Node:
    """One link in the queue: it stores an Order and points to the next node."""

    __slots__ = ("order", "next")

    def __init__(self, order):
        self.order = order
        self.next = None

    def __repr__(self):
        return "Node(order_id={0!r})".format(self.order.order_id)


class OrderQueue:
    """A First-In, First-Out queue of Order objects."""

    def __init__(self):
        self._front = None
        self._rear = None
        self._size = 0

    # ------------------------------------------------------------------
    # Core queue operations
    # ------------------------------------------------------------------
    def enqueue(self, order):
        """Add an order at the rear of the queue. O(1)."""
        new_node = Node(order)

        if self._rear is None:
            # The queue was empty, so the new node is both front and rear.
            self._front = new_node
            self._rear = new_node
        else:
            # Link the old rear to the new node and move the rear pointer.
            self._rear.next = new_node
            self._rear = new_node

        self._size += 1

    def dequeue(self):
        """Remove and return the order at the front of the queue. O(1).

        Raises IndexError when the queue is empty; the caller decides how to
        report that to the user.
        """
        if self.is_empty():
            raise IndexError("Cannot dequeue: the queue is empty.")

        node = self._front
        self._front = node.next

        # If the queue just became empty, the rear must be cleared too,
        # otherwise it would keep pointing at a removed node.
        if self._front is None:
            self._rear = None

        node.next = None
        self._size -= 1
        return node.order

    def peek(self):
        """Return the front order without removing it. O(1)."""
        if self.is_empty():
            raise IndexError("Cannot peek: the queue is empty.")
        return self._front.order

    def is_empty(self):
        """Return True when there is nothing waiting in the queue. O(1)."""
        return self._front is None

    @property
    def size(self):
        """Number of orders currently waiting in the queue. O(1)."""
        return self._size

    def __len__(self):
        return self._size

    # ------------------------------------------------------------------
    # Traversal / search helpers
    # ------------------------------------------------------------------
    def traverse(self):
        """Return all orders from front to rear as a list, without removing them.

        This is the traversal operation: it walks the chain of nodes using the
        next pointers, which is exactly how a linked queue is inspected.
        """
        orders = []
        current = self._front

        while current is not None:
            orders.append(current.order)
            current = current.next

        return orders

    def search(self, order_id):
        """Find an order by ID.

        Returns (order, position) where position is 1 for the front. If the ID
        is not present, returns (None, -1). This is a linear search, O(n).
        """
        current = self._front
        position = 1

        while current is not None:
            if current.order.order_id == order_id:
                return current.order, position
            current = current.next
            position += 1

        return None, -1

    def __repr__(self):
        return "OrderQueue(size={0}, orders={1!r})".format(
            self._size, self.traverse()
        )
