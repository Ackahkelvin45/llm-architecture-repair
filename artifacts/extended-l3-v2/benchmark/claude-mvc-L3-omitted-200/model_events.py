"""Domain event definitions used to track order lifecycle history."""

import time


class OrderStatus:
    """Enumerates the possible states of an order."""

    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"


class OrderEvent:
    """A single recorded fact about an order's lifecycle."""

    def __init__(self, order_id, event_type, timestamp=None):
        self.order_id = order_id
        self.event_type = event_type
        self.timestamp = timestamp if timestamp is not None else time.time()

    def __repr__(self):
        return f"OrderEvent(order_id={self.order_id}, type={self.event_type})"


class OrderEventLog:
    """Accumulates OrderEvent records and exposes per-order history."""

    def __init__(self):
        self._events = []

    def record(self, order_id, event_type):
        event = OrderEvent(order_id, event_type)
        self._events.append(event)
        return event

    def history_for(self, order_id):
        return [e for e in self._events if e.order_id == order_id]