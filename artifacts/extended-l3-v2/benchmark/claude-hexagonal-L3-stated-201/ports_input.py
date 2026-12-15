from abc import ABC, abstractmethod


class PlaceOrderPort(ABC):
    """Driving port describing the boundary contract for placing an order.

    Independent of core and adapters; driving adapters call through this
    interface and core exposes it via a concrete service implementation.
    """

    @abstractmethod
    def place_order(self, customer_id, items):
        raise NotImplementedError