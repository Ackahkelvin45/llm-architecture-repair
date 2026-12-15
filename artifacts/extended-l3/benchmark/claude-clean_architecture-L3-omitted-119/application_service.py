import uuid

from domain_entity import Order, OrderItem
from domain_value_objects import Money, Address
from domain_repository import OrderRepository
from domain_exceptions import DomainError
from application_interfaces import PaymentGateway, NotificationService
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Application service orchestrating the order placement, retrieval, and cancellation use cases.

    This class holds the core business workflow: it coordinates domain entities
    and delegates to infrastructure ports (repository, payment gateway,
    notification service) without knowing their concrete implementations.
    """

    def __init__(self, order_repository: OrderRepository, payment_gateway: PaymentGateway,
                 notification_service: NotificationService):
        self._orders = order_repository
        self._payments = payment_gateway
        self._notifications = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        address = Address(request.street, request.city, request.postal_code, request.country)
        order_id = str(uuid.uuid4())
        order = Order(order_id, request.customer_id, address)

        for item_req in request.items:
            price = Money(item_req.unit_price, request.currency)
            order.add_item(OrderItem(item_req.product_id, item_req.name, price, item_req.quantity))

        order.confirm()
        total = order.total()

        charged = self._payments.charge(order.customer_id, total.amount)
        if not charged:
            order.cancel()
            self._orders.save(order)
            raise DomainError("Payment was declined")

        order.mark_paid()
        self._orders.save(order)
        self._notifications.notify(order.customer_id, f"Order {order.order_id} placed successfully")

        return OrderResponse(order.order_id, order.status, total.amount, total.currency)

    def get_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise DomainError(f"Order {order_id} not found")
        total = order.total()
        return OrderResponse(order.order_id, order.status, total.amount, total.currency)

    def cancel_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise DomainError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)
        total = order.total()
        return OrderResponse(order.order_id, order.status, total.amount, total.currency)