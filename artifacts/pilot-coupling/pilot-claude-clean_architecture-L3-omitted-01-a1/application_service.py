"""Application service implementing the order placement use case (business logic)."""

from domain_entities import Order, OrderItem, Customer
from domain_value_objects import Money, Address
from domain_exceptions import InsufficientStockError, OrderNotFoundError
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Coordinates domain entities and repositories to fulfill order use cases."""

    def __init__(self, order_repository, stock_repository, id_generator, notification_gateway,
                 price_lookup):
        self._orders = order_repository
        self._stock = stock_repository
        self._ids = id_generator
        self._notifier = notification_gateway
        self._price_lookup = price_lookup  # dict-like: product_id -> Money

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        """Validate stock, build the Order aggregate, persist it, and notify the customer."""
        order_items = []
        for dto in request.items:
            available = self._stock.get_stock(dto.product_id)
            if available < dto.quantity:
                raise InsufficientStockError(
                    f"Not enough stock for product {dto.product_id}: "
                    f"requested {dto.quantity}, available {available}"
                )
            unit_price = self._price_lookup[dto.product_id]
            order_items.append(OrderItem(dto.product_id, dto.quantity, unit_price))

        for dto in request.items:
            self._stock.reserve(dto.product_id, dto.quantity)

        address = Address(request.street, request.city, request.postal_code, request.country)
        order_id = self._ids.next_id()
        order = Order(order_id, request.customer_id, order_items, address)
        order.confirm()

        self._orders.save(order)
        self._notifier.notify_order_placed(order.customer_id, order.order_id)

        total = order.total()
        return OrderResponse(order.order_id, order.customer_id, order.status,
                              total.amount, total.currency)

    def get_order(self, order_id: str) -> OrderResponse:
        """Fetch a previously placed order and translate it into a response DTO."""
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        total = order.total()
        return OrderResponse(order.order_id, order.customer_id, order.status,
                              total.amount, total.currency)