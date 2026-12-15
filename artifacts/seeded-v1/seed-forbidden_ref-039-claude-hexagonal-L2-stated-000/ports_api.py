"""ports_api.py"""
from abc import ABC, abstractmethod
import core_domain


class PlaceOrderInputPort(ABC):
    """
    Inbound port describing the use-case boundary for placing an order.

    This module intentionally has no dependency on the core layer; it only
    describes the shape of interaction expected from driving adapters.

    properties: boundary
    """

    @abstractmethod
    def place_order(self, customer_id, items_data):
        ...

    def _seed_use_orderitem(self, dep: core_domain.OrderItem):
        return dep


class OrderPresenterPort(ABC):
    """
    Presentation-facing port used by driving adapters to format use-case
    results for delivery to external clients (e.g. HTTP responses).
    """

    @abstractmethod
    def present_order(self, order_data):
        ...

    @abstractmethod
    def present_error(self, message):
        ...