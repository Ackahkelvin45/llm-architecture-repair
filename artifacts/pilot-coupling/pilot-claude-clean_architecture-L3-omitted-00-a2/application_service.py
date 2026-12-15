from domain_entities import Order, OrderItem
from domain_value_objects import Money
from domain_repositories import OrderRepository, CustomerRepository
from domain_exceptions import CustomerNotFoundError, OrderNotFoundError
from application_interfaces import IdGenerator, NotificationPort
from application_dto import PlaceOrderRequest, OrderResponse, OrderItemResponse


class OrderService:
    """Application service orchestrating the order placement use case; holds core business logic."""

    def __init__(
        self,
        order_repo: OrderRepository,
        customer_repo: CustomerRepository,
        id_generator: IdGenerator,
        notifier: NotificationPort,
    ):
        self._order_repo = order_repo
        self._customer_repo = customer_repo
        self._id_generator = id_generator
        self._notifier = notifier

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        customer = self._customer_repo.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order_id = self._id_generator.next_id("ORD")
        order = Order(order_id=order_id, customer_id=customer.customer_id, currency=request.currency)

        for item_req in request.items:
            price = Money(item_req.unit_price, item_req.currency)
            order.add_item(OrderItem(item_req.product_id, item_req.name, price, item_req.quantity))

        order.mark_paid()  # simplified flow: payment is assumed immediate on placement
        self._order_repo.save(order)

        total = order.total()
        self._notifier.notify_order_placed(customer.email, order.order_id, total.amount)

        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self._order_repo.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._order_repo.save(order)
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._order_repo.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def _to_response(self, order: Order) -> OrderResponse:
        items = [
            OrderItemResponse(
                product_id=i.product_id,
                name=i.name,
                unit_price=i.unit_price.amount,
                quantity=i.quantity,
                subtotal=i.subtotal().amount,
            )
            for i in order.items
        ]
        total_amount = order.total().amount if order.items else 0.0
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            total_amount=total_amount,
            currency=order.currency,
            items=items,
        )