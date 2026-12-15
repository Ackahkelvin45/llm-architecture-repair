"""Application layer: use cases / business workflows."""

from typing import List

from application_gateway import OrderRepository, PaymentGateway
from domain_entity import DomainError, Order, OrderItem


class OrderPlacementService:
    """Coordinates the use case of placing a customer order.

    Holds the application business logic: building the aggregate,
    validating it, charging payment and persisting the result.
    """

    def __init__(self, repository: OrderRepository, payments: PaymentGateway) -> None:
        self._repository = repository
        self._payments = payments

    def place_order(
        self,
        customer_id: str,
        raw_items: List[dict],
        currency: str = "USD",
    ) -> Order:
        """Place an order from raw input and return the persisted aggregate."""
        order = Order(customer_id=customer_id, currency=currency)

        for raw in raw_items:
            order.add_item(
                OrderItem(
                    product_id=raw["product_id"],
                    name=raw["name"],
                    unit_price=raw["unit_price"],
                    quantity=raw["quantity"],
                )
            )

        try:
            order.place()
        except ValueError as exc:
            raise DomainError(str(exc)) from exc

        reference = self._payments.charge(order.id.hex, order.total, order.currency)
        order.status = "PAID"

        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Look up an existing order, raising if it is not found."""
        order = self._repository.get(order_id)
        if order is None:
            raise DomainError(f"order {order_id} not found")
        return order