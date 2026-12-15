import uuid
from decimal import Decimal

from domain_entity import Order, OrderItem
from domain_repository import OrderRepositoryInterface, CustomerRepositoryInterface
from domain_value_objects import Money
from domain_exceptions import (
    OrderNotFoundError,
    CustomerNotFoundError,
    PaymentFailedError,
)
from application_dto import PlaceOrderRequest, PlaceOrderResponse, OrderStatusResponse
from application_interfaces import PaymentGatewayInterface, NotificationServiceInterface


class OrderService:
    """Application service coordinating the order placement and fulfilment business workflow."""

    def __init__(
        self,
        order_repository: OrderRepositoryInterface,
        customer_repository: CustomerRepositoryInterface,
        payment_gateway: PaymentGatewayInterface,
        notification_service: NotificationServiceInterface,
    ):
        self._orders = order_repository
        self._customers = customer_repository
        self._payments = payment_gateway
        self._notifications = notification_service

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        customer = self._customers.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order_items = [
            OrderItem(
                product_id=dto.product_id,
                quantity=dto.quantity,
                unit_price=Money(Decimal(dto.unit_price), dto.currency),
            )
            for dto in request.items
        ]

        order_id = str(uuid.uuid4())
        order = Order(order_id=order_id, customer_id=customer.customer_id, items=order_items)
        self._orders.save(order)
        self._notifications.notify_order_placed(customer.customer_id, order.order_id)

        total = order.total()
        return PlaceOrderResponse(
            order_id=order.order_id,
            status=order.status.value,
            total_amount=str(total.amount),
            currency=total.currency,
        )

    def pay_order(self, order_id: str) -> OrderStatusResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")

        total = order.total()
        charged = self._payments.charge(order.customer_id, total)
        if not charged:
            raise PaymentFailedError(f"Payment failed for order {order_id}")

        order.mark_as_paid()
        self._orders.save(order)
        self._notifications.notify_order_paid(order.customer_id, order.order_id)

        return OrderStatusResponse(order_id=order.order_id, status=order.status.value)

    def cancel_order(self, order_id: str) -> OrderStatusResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")

        order.cancel()
        self._orders.save(order)
        return OrderStatusResponse(order_id=order.order_id, status=order.status.value)

    def get_order_status(self, order_id: str) -> OrderStatusResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return OrderStatusResponse(order_id=order.order_id, status=order.status.value)