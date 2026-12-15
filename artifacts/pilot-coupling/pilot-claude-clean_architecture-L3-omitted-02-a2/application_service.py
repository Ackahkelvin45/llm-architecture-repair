from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_exceptions import CustomerNotFoundError, OrderNotFoundError
from domain_repository import OrderRepository, CustomerRepository
from application_interfaces import IdGenerator, NotificationGateway
from application_dto import PlaceOrderRequest, OrderResponse


class OrderService:
    """Application service that coordinates the order placement business logic."""

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        id_generator: IdGenerator,
        notification_gateway: NotificationGateway,
    ):
        self._orders = order_repository
        self._customers = customer_repository
        self._ids = id_generator
        self._notifications = notification_gateway

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        customer = self._customers.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order_id = self._ids.next_id()
        order = Order(order_id, customer.customer_id)
        for item_req in request.items:
            money = Money(item_req.unit_price_amount, item_req.currency)
            order.add_item(OrderItem(item_req.product_id, item_req.quantity, money))

        order.place()
        self._orders.save(order)
        self._notifications.notify_order_placed(order, customer)
        return self._to_response(order)

    def get_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def cancel_order(self, order_id) -> OrderResponse:
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)
        customer = self._customers.get_by_id(order.customer_id)
        self._notifications.notify_order_cancelled(order, customer)
        return self._to_response(order)

    @staticmethod
    def _to_response(order) -> OrderResponse:
        total = order.total()
        return OrderResponse(
            order.order_id,
            order.customer_id,
            order.status.value,
            total.amount,
            total.currency,
        )