import itertools

from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_exceptions import (
    OrderNotFoundError,
    CustomerNotFoundError,
    EmptyOrderError,
)
from domain_repository import OrderRepository, CustomerRepository
from application_ports import PaymentGateway, NotificationService
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Coordinates order placement, payment, and notification business logic."""

    _id_counter = itertools.count(1)

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        payment_gateway: PaymentGateway,
        notification_service: NotificationService,
    ):
        self._orders = order_repository
        self._customers = customer_repository
        self._payments = payment_gateway
        self._notifications = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        customer = self._customers.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order_id = next(self._id_counter)
        order = Order(order_id=order_id, customer_id=customer.customer_id)

        for item_req in request.items:
            price = Money(item_req.unit_price, item_req.currency)
            order.add_item(OrderItem(item_req.product_id, item_req.quantity, price))

        total = order.calculate_total()
        self._payments.charge(customer.customer_id, total)
        order.mark_paid()
        self._orders.save(order)
        self._notifications.notify(
            customer.customer_id,
            f"Order {order.order_id} placed and paid, total {total}",
        )

        return self._to_response(order)

    def get_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def cancel_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)
        self._notifications.notify(
            order.customer_id, f"Order {order.order_id} cancelled"
        )
        return self._to_response(order)

    def _to_response(self, order: Order) -> OrderResponse:
        try:
            total = order.calculate_total()
            amount, currency = total.amount, total.currency
        except EmptyOrderError:
            amount, currency = 0.0, "USD"
        return OrderResponse(
            order.order_id, order.customer_id, order.status.value, amount, currency
        )