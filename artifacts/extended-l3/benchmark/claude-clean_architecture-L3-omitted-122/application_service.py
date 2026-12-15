"""Application services orchestrating domain objects to fulfill use cases."""

from domain_entity import Order, OrderItem
from domain_repository import OrderRepository, CustomerRepository, ProductRepository
from application_interfaces import NotificationGateway
from application_dto import PlaceOrderRequest, PlaceOrderResponse
from domain_exceptions import CustomerNotFoundError, OrderNotFoundError


class OrderService:
    """Application service orchestrating the order placement use case.

    Holds the core business logic for creating, placing, cancelling and
    retrieving orders by coordinating domain entities and repository ports.
    """

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        product_repository: ProductRepository,
        notification_gateway: NotificationGateway,
    ):
        self._orders = order_repository
        self._customers = customer_repository
        self._products = product_repository
        self._notifier = notification_gateway

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        """Validates, builds and persists a new order, then notifies listeners."""
        customer = self._customers.get(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {request.customer_id} not found")

        order_id = self._orders.next_identity()
        order = Order(
            order_id=order_id,
            customer_id=customer.customer_id,
            currency=request.currency,
        )

        for item_request in request.items:
            product = self._products.get(item_request.product_id)
            if product is None:
                raise OrderNotFoundError(
                    f"Product {item_request.product_id} not found"
                )
            product.reserve(item_request.quantity)
            self._products.save(product)
            order_item = OrderItem(
                product_id=product.product_id,
                quantity=item_request.quantity,
                unit_price=product.unit_price,
            )
            order.add_item(order_item)

        order.place()
        self._orders.save(order)
        self._notifier.notify_order_placed(order, customer)

        total = order.total()
        return PlaceOrderResponse(
            order_id=order.order_id,
            status=order.status.value,
            total_amount=total.amount,
            currency=total.currency,
        )

    def cancel_order(self, order_id: str) -> None:
        """Cancels an existing order identified by order_id."""
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._orders.save(order)

    def get_order(self, order_id: str):
        """Retrieves an existing order, raising if it does not exist."""
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order