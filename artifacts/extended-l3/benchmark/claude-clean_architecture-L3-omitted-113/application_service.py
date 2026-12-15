"""Application services implementing the order placement business logic."""

from domain_entity import Order, OrderItem
from domain_exceptions import ProductNotFoundError, OrderNotFoundError
from application_dto import (
    PlaceOrderRequest,
    OrderResponse,
    OrderItemResponse,
)


class ProductCatalogService:
    """Encapsulates business rules for validating and reserving product stock."""

    def __init__(self, product_repository):
        self._product_repository = product_repository

    def get_product(self, product_id: str):
        product = self._product_repository.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundError(f"Product '{product_id}' was not found.")
        return product

    def reserve(self, product_id: str, quantity: int):
        product = self.get_product(product_id)
        product.reserve(quantity)
        self._product_repository.save(product)
        return product


class OrderService:
    """Core application service that implements the order placement business logic."""

    def __init__(
        self,
        order_repository,
        product_catalog_service: ProductCatalogService,
        id_generator,
        notification_gateway,
    ):
        self._order_repository = order_repository
        self._product_catalog_service = product_catalog_service
        self._id_generator = id_generator
        self._notification_gateway = notification_gateway

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        order_items = []
        for item_request in request.items:
            product = self._product_catalog_service.reserve(
                item_request.product_id, item_request.quantity
            )
            order_items.append(
                OrderItem(product.product_id, item_request.quantity, product.price)
            )

        order_id = self._id_generator.next_id()
        order = Order(order_id, request.customer_id, order_items)
        order.confirm()

        self._order_repository.save(order)
        self._notification_gateway.notify_order_placed(order)
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order '{order_id}' was not found.")
        order.cancel()
        self._order_repository.save(order)
        self._notification_gateway.notify_order_cancelled(order)
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order '{order_id}' was not found.")
        return self._to_response(order)

    def _to_response(self, order) -> OrderResponse:
        items = [
            OrderItemResponse(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                subtotal=item.subtotal().amount,
            )
            for item in order.items
        ]
        total = order.total()
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=items,
            total=total.amount,
            currency=total.currency,
        )