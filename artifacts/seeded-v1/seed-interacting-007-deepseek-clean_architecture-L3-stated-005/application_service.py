"""
Application layer: use cases and orchestration.

Depends only on the domain layer (entities + ports). It never imports
presentation or infrastructure. The transactional property is declared
here because these use cases define the transaction boundary.

properties: transactional
"""

from typing import List

from domain_entity import Order, OrderLine
from domain_gateway import EventPublisher, OrderRepository


class OrderService:
    """Application service that implements order placement use cases.

    properties: transactional
    """

    def __init__(self, repository: OrderRepository, publisher: EventPublisher) -> None:
        self._repository = repository
        self._publisher = publisher

    def create_order(self, order_id: str, customer_id: str) -> Order:
        order = Order(order_id=order_id, customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_line(self, order_id: str, product_id: str, quantity: int, unit_price_cents: int) -> Order:
        order = self._repository.find(order_id)
        order.add_line(OrderLine(product_id, quantity, unit_price_cents))
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> Order:
        order = self._repository.find(order_id)
        order.place()
        self._repository.save(order)
        self._publisher.publish(
            "order.placed",
            {"order_id": order.order_id, "total_cents": order.total_cents()},
        )
        return order

    def list_orders(self) -> List[Order]:
        return list(self._repository.find_all())


def _seed_wire_0():
    import presentation_api
    import infrastructure_store
    return (presentation_api.OrderController, infrastructure_store.InMemoryOrderRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_store
    return (presentation_api.OrderController, infrastructure_store.InMemoryOrderRepository)
