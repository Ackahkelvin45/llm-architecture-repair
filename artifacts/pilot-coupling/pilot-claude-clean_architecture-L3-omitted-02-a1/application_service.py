"""Application services orchestrating domain entities and ports.

Contains the primary business use-case logic for placing and cancelling
orders. This layer depends only on domain abstractions and application
interfaces -- never on concrete infrastructure classes.
"""

from typing import List

from domain_entity import Order, OrderItem
from domain_value_objects import Address, Money
from domain_repository import OrderRepository, ProductRepository
from domain_exceptions import (
    OrderNotFoundError,
    ProductNotFoundError,
    InvalidOrderStateError,
)
from application_interfaces import PaymentGateway, NotificationService
from application_dto import (
    PlaceOrderRequest,
    OrderResponse,
    OrderItemResponse,
)


class OrderService:
    """Coordinates the order placement workflow -- the core business logic.

    Responsibilities:
      * validate incoming requests against product catalogue and stock
      * build and persist the Order aggregate
      * charge payment through the PaymentGateway port
      * notify the customer through the NotificationService port
      * translate domain state into response DTOs for the presentation layer
    """

    def __init__(
        self,
        order_repository: OrderRepository,
        product_repository: ProductRepository,
        payment_gateway: PaymentGateway,
        notification_service: NotificationService,
    ):
        self._orders = order_repository
        self._products = product_repository
        self._payments = payment_gateway
        self._notifications = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        if not request.items:
            raise InvalidOrderStateError("An order requires at least one item")

        address = Address(
            street=request.street,
            city=request.city,
            postal_code=request.postal_code,
            country=request.country,
        )
        order_id = self._orders.next_identity()
        order = Order(order_id=order_id, customer_id=request.customer_id, shipping_address=address)

        reserved: List[tuple] = []  # (product, quantity) for potential rollback
        try:
            for line in request.items:
                product = self._products.get(line.product_id)
                if product is None:
                    raise ProductNotFoundError(f"Product '{line.product_id}' not found")
                product.reserve(line.quantity)
                reserved.append((product, line.quantity))
                self._products.save(product)
                order.add_item(OrderItem(product.product_id, line.quantity, product.price))

            order.place()
            total = order.total()
            transaction_id = self._payments.charge(order.customer_id, total)
            self._orders.save(order)
            self._notifications.notify_order_placed(order.customer_id, order.order_id)
            return self._to_response(order, transaction_id)
        except Exception:
            self._rollback_reservations(reserved)
            raise

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order '{order_id}' not found")

        order.cancel()
        for item in order.items:
            product = self._products.get(item.product_id)
            if product is not None:
                product.release(item.quantity)
                self._products.save(product)

        self._orders.save(order)
        self._notifications.notify_order_cancelled(order.customer_id, order.order_id)
        return self._to_response(order, transaction_id="")

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order '{order_id}' not found")
        return self._to_response(order, transaction_id="")

    def _rollback_reservations(self, reserved) -> None:
        for product, quantity in reserved:
            product.release(quantity)
            self._products.save(product)

    def _to_response(self, order: Order, transaction_id: str) -> OrderResponse:
        currency = order.items[0].unit_price.currency if order.items else "USD"
        total = Money(0, currency)
        item_dtos = []
        for item in order.items:
            subtotal = item.subtotal()
            total = total.add(subtotal)
            item_dtos.append(
                OrderItemResponse(
                    product_id=item.product_id,
                    quantity=item.quantity,
                    unit_price_cents=item.unit_price.amount_cents,
                    subtotal_cents=subtotal.amount_cents,
                )
            )
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            currency=currency,
            total_cents=total.amount_cents,
            items=item_dtos,
            transaction_id=transaction_id,
        )