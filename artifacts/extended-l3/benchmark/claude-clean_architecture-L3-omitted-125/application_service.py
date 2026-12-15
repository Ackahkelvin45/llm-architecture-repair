"""Application layer use cases orchestrating domain objects.

This module contains the OrderService, which holds the business logic
for placing, cancelling and retrieving orders. It depends only on the
abstract repository and gateway interfaces defined by the domain and
application layers respectively.
"""
from domain_entity import Order, OrderItem
from domain_repository import OrderRepository, ProductRepository
from domain_exceptions import ProductNotFoundError, OrderNotFoundError
from application_interfaces import NotificationGateway
from application_dto import (
    PlaceOrderRequest,
    PlaceOrderResponse,
    OrderItemResponse,
)


class OrderService:
    """Coordinates order placement, cancellation and retrieval use cases.

    This class contains the core business logic orchestration for the
    order-placement feature, delegating persistence to repositories and
    domain rule enforcement to entities. It is the primary entry point
    for the application layer.
    """

    def __init__(
        self,
        order_repository: OrderRepository,
        product_repository: ProductRepository,
        notification_gateway: NotificationGateway,
    ):
        self._orders = order_repository
        self._products = product_repository
        self._notifier = notification_gateway

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        """Place a new order after validating and reserving stock."""
        order_id = self._orders.next_identity()
        order = Order(order_id, request.customer_id)

        for item_req in request.items:
            product = self._products.get(item_req.product_id)
            if product is None:
                raise ProductNotFoundError(item_req.product_id)
            product.reserve(item_req.quantity)
            order.add_item(
                OrderItem(product.product_id, item_req.quantity, product.price)
            )
            self._products.save(product)

        self._orders.save(order)
        self._notifier.notify_order_placed(
            order.customer_id, order.order_id, str(order.total())
        )
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> PlaceOrderResponse:
        """Cancel an existing order and release any reserved stock."""
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(order_id)

        for item in order.items:
            product = self._products.get(item.product_id)
            if product is not None:
                product.release(item.quantity)
                self._products.save(product)

        order.cancel()
        self._orders.save(order)
        self._notifier.notify_order_cancelled(order.customer_id, order.order_id)
        return self._to_response(order)

    def get_order(self, order_id: str) -> PlaceOrderResponse:
        """Retrieve details for an existing order."""
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(order_id)
        return self._to_response(order)

    @staticmethod
    def _to_response(order: Order) -> PlaceOrderResponse:
        """Map a domain Order into an application-level response DTO."""
        items = [
            OrderItemResponse(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=str(item.unit_price),
                subtotal=str(item.subtotal()),
            )
            for item in order.items
        ]
        return PlaceOrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=items,
            total=str(order.total()),
        )