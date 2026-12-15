from domain_entity import Order, OrderItem
from domain_exceptions import (
    InsufficientStockError,
    ProductNotFoundError,
    CustomerNotFoundError,
    InvalidOrderError,
)
from application_dto import PlaceOrderRequest, OrderResponse, OrderItemResponse


class OrderService:
    """Holds the core business logic for placing and retrieving customer orders."""

    def __init__(
        self,
        order_repository,
        product_repository,
        customer_repository,
        payment_gateway,
        notification_service,
    ):
        self._orders = order_repository
        self._products = product_repository
        self._customers = customer_repository
        self._payment_gateway = payment_gateway
        self._notifications = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        if not request.items:
            raise InvalidOrderError("order must contain at least one item")

        customer = self._customers.get(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(request.customer_id)

        order_items = []
        for item_req in request.items:
            product = self._products.get(item_req.product_id)
            if product is None:
                raise ProductNotFoundError(item_req.product_id)
            if item_req.quantity > product.stock_quantity:
                raise InsufficientStockError(item_req.product_id)
            product.reserve(item_req.quantity)
            self._products.save(product)
            order_items.append(
                OrderItem(product.product_id, item_req.quantity, product.price)
            )

        order_id = self._orders.next_id()
        order = Order(order_id, request.customer_id, order_items)
        total = order.total()

        self._payment_gateway.charge(request.customer_id, total)
        order.confirm()
        self._orders.save(order)
        self._notifications.notify_order_confirmed(request.customer_id, order.order_id)

        return self._to_response(order)

    def get_order(self, order_id) -> OrderResponse:
        order = self._orders.get(order_id)
        if order is None:
            raise InvalidOrderError(f"order {order_id} not found")
        return self._to_response(order)

    def _to_response(self, order) -> OrderResponse:
        items = [
            OrderItemResponse(i.product_id, i.quantity, str(i.subtotal()))
            for i in order.items
        ]
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            total=str(order.total()),
            items=items,
        )