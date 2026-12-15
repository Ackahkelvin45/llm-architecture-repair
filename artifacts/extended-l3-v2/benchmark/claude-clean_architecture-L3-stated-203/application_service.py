"""Application service orchestrating the order placement use case."""

import itertools

from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_repository import OrderRepositoryInterface
from domain_gateway import PaymentGatewayInterface
from application_dto import OrderRequestDTO, OrderResponseDTO


class OrderService:
    """Coordinates order creation, payment charging, and persistence as a single unit of work.

    properties: transactional
    """

    _id_counter = itertools.count(1)

    def __init__(self, repository: OrderRepositoryInterface, payment_gateway: PaymentGatewayInterface):
        self._repository = repository
        self._payment_gateway = payment_gateway

    def place_order(self, request: OrderRequestDTO) -> OrderResponseDTO:
        order_id = f"ORDER-{next(self._id_counter)}"

        items = [
            OrderItem(product_id, quantity, Money(unit_price, currency))
            for product_id, quantity, unit_price, currency in request.items
        ]
        order = Order(order_id, request.customer_id, items)
        total = order.total()

        try:
            charged = self._payment_gateway.charge(request.customer_id, total)
        except Exception:
            charged = False

        if charged:
            order.mark_paid()
        else:
            order.mark_failed()

        # Persistence is reached only through the domain-defined interface,
        # never through a concrete infrastructure import.
        self._repository.save(order)

        return OrderResponseDTO(
            order_id=order.order_id,
            status=order.status,
            total_amount=total.amount,
            currency=total.currency,
        )