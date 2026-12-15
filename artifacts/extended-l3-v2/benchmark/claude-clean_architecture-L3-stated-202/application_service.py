"""Application service orchestrating the order placement use case."""

from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_gateway import PaymentGatewayInterface
from application_interfaces import UnitOfWorkInterface
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Coordinates order placement, persistence and payment charging.

    properties: transactional
    """

    def __init__(self, unit_of_work: UnitOfWorkInterface, payment_gateway: PaymentGatewayInterface):
        self._unit_of_work = unit_of_work
        self._payment_gateway = payment_gateway

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        order = Order(request.order_id, request.customer_id)
        for item_req in request.items:
            order.add_item(
                OrderItem(item_req.sku, item_req.quantity, Money(item_req.unit_price_cents))
            )
        order.mark_placed()

        with self._unit_of_work as uow:
            uow.orders.save(order)
            transaction_ref = self._payment_gateway.charge(order.customer_id, order.total())
            order.mark_paid()
            uow.orders.save(order)
            uow.commit()

        return OrderResponse(order.order_id, order.status, order.total().cents, transaction_ref)

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._unit_of_work.orders.get(order_id)
        return OrderResponse(order.order_id, order.status, order.total().cents)