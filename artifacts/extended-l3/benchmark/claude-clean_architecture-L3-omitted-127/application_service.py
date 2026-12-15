"""Application service orchestrating the order placement use case."""

from domain_entities import Order, OrderItem
from domain_value_objects import Money
from domain_exceptions import (
    CustomerNotFoundError,
    OrderNotFoundError,
    PaymentFailedError,
)
from domain_repositories import OrderRepository, CustomerRepository
from application_interfaces import PaymentGateway, OrderIdGenerator
from application_dto import PlaceOrderRequest, PlaceOrderResponse


class OrderService:
    """Business logic use case for placing, paying and cancelling orders."""

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        payment_gateway: PaymentGateway,
        id_generator: OrderIdGenerator,
    ):
        self._orders = order_repository
        self._customers = customer_repository
        self._payments = payment_gateway
        self._ids = id_generator

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        """Validate request, build order, charge payment, persist and return response."""
        customer = self._customers.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order = Order(self._ids.next_id(), request.customer_id, request.currency)
        for item_dto in request.items:
            unit_price = Money(item_dto.unit_price, request.currency)
            order.add_item(OrderItem(item_dto.product_id, item_dto.quantity, unit_price))

        total = order.total()
        charged = self._payments.charge(customer.customer_id, total.amount, total.currency)
        if not charged:
            raise PaymentFailedError("Payment gateway declined the charge")

        order.mark_paid()
        self._orders.save(order)

        return PlaceOrderResponse(order.order_id, order.status.value, total.amount, total.currency)

    def cancel_order(self, order_id: str) -> None:
        """Cancel an existing order identified by order_id."""
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)

    def get_order_status(self, order_id: str) -> str:
        """Return the current status string for a given order."""
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order.status.value