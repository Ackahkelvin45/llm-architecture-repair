from domain_entities import Order, OrderItem
from domain_exceptions import OrderNotFoundError, InsufficientStockError
from domain_repositories import OrderRepository, ProductRepository
from application_ports import IdGenerator, NotificationService
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Application service holding the business logic for order placement."""

    def __init__(
        self,
        order_repository: OrderRepository,
        product_repository: ProductRepository,
        id_generator: IdGenerator,
        notification_service: NotificationService,
    ):
        self._orders = order_repository
        self._products = product_repository
        self._ids = id_generator
        self._notifier = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        order_id = self._ids.new_id()
        order = Order(order_id, request.customer_id)

        for item_req in request.items:
            available = self._products.get_stock(item_req.product_id)
            if available < item_req.quantity:
                raise InsufficientStockError(
                    f"Not enough stock for product {item_req.product_id}"
                )
            price = self._products.get_price(item_req.product_id)
            order.add_item(OrderItem(item_req.product_id, item_req.quantity, price))

        order.mark_placed()

        for item_req in request.items:
            self._products.reserve_stock(item_req.product_id, item_req.quantity)

        self._orders.save(order)
        self._notifier.notify_order_placed(order)
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)
        self._notifier.notify_order_cancelled(order)
        return self._to_response(order)

    def _to_response(self, order: Order) -> OrderResponse:
        total = order.total()
        items = [
            {
                "product_id": item.product_id,
                "quantity": item.quantity,
                "unit_price": item.unit_price.amount,
            }
            for item in order.items
        ]
        return OrderResponse(
            order.order_id,
            order.customer_id,
            order.status.value,
            total.amount,
            total.currency,
            items,
        )