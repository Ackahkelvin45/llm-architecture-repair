"""Application services orchestrating domain objects to fulfil use cases."""

from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_repository import OrderRepository
from domain_exceptions import OrderNotFoundError, PaymentFailedError

from application_dto import PlaceOrderRequest, OrderResponse
from application_interfaces import PaymentGateway, NotificationService


class OrderService:
    """Coordinates order placement, retrieval and cancellation use cases.

    This class holds the primary business logic orchestration for the
    order placement feature, delegating persistence and side-effects to
    injected ports while enforcing domain invariants via the Order entity.
    """

    def __init__(
        self,
        repository: OrderRepository,
        payment_gateway: PaymentGateway,
        notification_service: NotificationService,
    ):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notification_service = notification_service

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        """Create, validate, charge and persist a new order."""
        order_id = self._repository.next_id()
        order = Order(order_id=order_id, customer_id=request.customer_id)

        for dto in request.items:
            price = Money(dto.unit_price, request.currency)
            order.add_item(OrderItem(dto.product_id, dto.name, price, dto.quantity))

        order.ensure_not_empty()
        total = order.total()

        charged = self._payment_gateway.charge(
            customer_id=order.customer_id,
            amount=total.amount,
            currency=total.currency,
        )
        if not charged:
            raise PaymentFailedError(f"Payment declined for order {order.order_id}")

        order.mark_as_paid()
        self._repository.save(order)
        self._notification_service.notify_order_placed(order)

        return OrderResponse.from_order(order)

    def get_order(self, order_id: str) -> OrderResponse:
        """Retrieve an existing order by identifier."""
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} was not found")
        return OrderResponse.from_order(order)

    def cancel_order(self, order_id: str) -> OrderResponse:
        """Cancel an existing order and persist the new state."""
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} was not found")
        order.cancel()
        self._repository.save(order)
        self._notification_service.notify_order_cancelled(order)
        return OrderResponse.from_order(order)