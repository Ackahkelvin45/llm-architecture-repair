"""Application services (use cases).

OrderService orchestrates domain entities and ports to fulfil the
"place an order" use case. It contains the business workflow logic
but delegates business invariants to the domain entities themselves.
"""

from decimal import Decimal

from domain_entity import Order, OrderItem, Customer
from domain_value_objects import Money
from domain_repository import OrderRepository, CustomerRepository
from domain_exceptions import (
    CustomerNotFoundError,
    PaymentFailedError,
    OrderNotFoundError,
)
from application_dto import PlaceOrderRequest, PlaceOrderResponse
from application_interfaces import PaymentGatewayPort, NotificationPort


class OrderService:
    """Coordinates the order placement workflow.

    This is the primary holder of business logic for the use case:
    validating input, building the domain aggregate, charging
    payment, persisting results and triggering notifications.
    """

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        payment_gateway: PaymentGatewayPort,
        notification_service: NotificationPort,
    ):
        self._order_repository = order_repository
        self._customer_repository = customer_repository
        self._payment_gateway = payment_gateway
        self._notification_service = notification_service

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        """Execute the place-order use case end to end.

        Steps:
          1. Look up the customer.
          2. Build the Order aggregate from the request DTO.
          3. Attempt to charge payment for the order total.
          4. Mark the order paid (or let it remain pending on failure).
          5. Persist the order.
          6. Notify observers.
          7. Return a response DTO.
        """
        customer = self._customer_repository.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(
                f"No customer found with id {request.customer_id}"
            )

        order_id = self._order_repository.next_identity()
        order = Order(order_id, customer, currency=request.currency)

        for item_req in request.items:
            unit_price = Money(Decimal(item_req.unit_price), request.currency)
            order.add_item(
                OrderItem(
                    product_id=item_req.product_id,
                    name=item_req.name,
                    unit_price=unit_price,
                    quantity=item_req.quantity,
                )
            )

        total = order.total()
        charged = self._payment_gateway.charge(customer.customer_id, total)
        if not charged:
            self._order_repository.save(order)
            raise PaymentFailedError(
                f"Payment of {total} failed for customer {customer.customer_id}"
            )

        order.mark_paid()
        self._order_repository.save(order)
        self._notification_service.notify_order_placed(order)

        return PlaceOrderResponse(
            order_id=order.order_id,
            status=order.status,
            total_amount=str(total.amount),
            currency=total.currency,
        )

    def get_order_status(self, order_id) -> str:
        """Retrieve the current status string of an existing order."""
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"No order found with id {order_id}")
        return order.status