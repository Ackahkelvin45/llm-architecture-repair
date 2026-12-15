"""Application layer use cases orchestrating domain entities and
outer-layer collaborators through injected interfaces.
"""

from domain_entities import Order, OrderItem
from domain_exceptions import (
    ProductNotFoundError,
    CustomerNotFoundError,
    InsufficientStockError,
    InvalidOrderError,
)
from application_dto import PlaceOrderRequest, PlaceOrderResponse, OrderItemResponse


class OrderService:
    """Coordinates the order placement use case.

    Holds the core business logic: validating the request, checking
    stock availability, computing totals, persisting the resulting
    order and dispatching notifications. Depends only on abstractions
    (repositories and gateways) injected via the constructor.
    """

    def __init__(self, product_repository, customer_repository, order_repository,
                 id_generator, notification_gateway):
        self._product_repository = product_repository
        self._customer_repository = customer_repository
        self._order_repository = order_repository
        self._id_generator = id_generator
        self._notification_gateway = notification_gateway

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        if not request.items:
            raise InvalidOrderError("Cannot place an order with no items")

        customer = self._customer_repository.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer '{request.customer_id}' not found")

        order_items = []
        touched_products = []

        for item_request in request.items:
            product = self._product_repository.get_by_id(item_request.product_id)
            if product is None:
                raise ProductNotFoundError(f"Product '{item_request.product_id}' not found")
            if not product.has_sufficient_stock(item_request.quantity):
                raise InsufficientStockError(
                    f"Insufficient stock for product '{product.product_id}'"
                )
            order_items.append(OrderItem(product.product_id, item_request.quantity, product.price))
            touched_products.append((product, item_request.quantity))

        # All validations passed: commit stock changes.
        for product, quantity in touched_products:
            product.decrease_stock(quantity)
            self._product_repository.save(product)

        order_id = self._id_generator.generate()
        order = Order(order_id, customer.customer_id, order_items)
        order.confirm()
        self._order_repository.save(order)

        self._notification_gateway.notify_order_placed(order)

        return self._to_response(order)

    @staticmethod
    def _to_response(order: Order) -> PlaceOrderResponse:
        total = order.total()
        item_responses = [
            OrderItemResponse(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price_cents=item.unit_price.amount_cents,
                subtotal_cents=item.subtotal().amount_cents,
            )
            for item in order.items
        ]
        return PlaceOrderResponse(
            order_id=order.order_id,
            status=order.status,
            total_cents=total.amount_cents,
            currency=total.currency,
            items=item_responses,
        )