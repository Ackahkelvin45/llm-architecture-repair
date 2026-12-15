"""Application service implementing the order placement use case."""
from domain_entity import Order, OrderItem
from domain_value_objects import Address
from domain_exceptions import (
    InvalidOrderError,
    ProductNotFoundError,
    PaymentFailedError,
    OrderNotFoundError,
)
from application_dto import OrderResponse, OrderItemResponse


class OrderService:
    """Application service orchestrating the order placement business logic."""

    def __init__(self, order_repository, product_repository, payment_gateway, notification_service):
        self._orders = order_repository
        self._products = product_repository
        self._payments = payment_gateway
        self._notifier = notification_service

    def place_order(self, request) -> OrderResponse:
        if not request.items:
            raise InvalidOrderError("An order must contain at least one item")

        address = Address(request.street, request.city, request.zip_code, request.country)
        order = Order(customer_id=request.customer_id, shipping_address=address)

        for item_req in request.items:
            product = self._products.get_by_id(item_req.product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {item_req.product_id} not found")
            product.decrease_stock(item_req.quantity)
            self._products.save(product)
            order_item = OrderItem(product.id, product.name, product.price, item_req.quantity)
            order.add_item(order_item)

        total = order.calculate_total()

        try:
            self._payments.charge(order.customer_id, total.amount, total.currency)
        except PaymentFailedError:
            order.cancel()
            self._orders.save(order)
            raise

        order.mark_paid()
        self._orders.save(order)
        self._notifier.notify(
            order.customer_id, f"Your order {order.id} has been placed successfully."
        )

        return self._to_response(order, total)

    def get_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        total = order.calculate_total()
        return self._to_response(order, total)

    @staticmethod
    def _to_response(order, total) -> OrderResponse:
        item_responses = [
            OrderItemResponse(
                i.product_id, i.product_name, i.unit_price.amount, i.quantity, i.subtotal().amount
            )
            for i in order.items
        ]
        return OrderResponse(order.id, order.status, total.amount, total.currency, item_responses)