from domain_entities import Order, OrderItem
from domain_exceptions import OrderNotFoundException
from domain_repositories import OrderRepository
from application_interfaces import IdGenerator, NotificationService
from application_dto import (
    PlaceOrderRequestDTO,
    OrderResponseDTO,
    OrderItemResponseDTO,
)


class OrderService:
    """Application service holding the business logic for placing and managing orders."""

    def __init__(self, repository: OrderRepository, id_generator: IdGenerator,
                 notifier: NotificationService):
        self._repository = repository
        self._id_generator = id_generator
        self._notifier = notifier

    def place_order(self, request: PlaceOrderRequestDTO) -> OrderResponseDTO:
        """Creates a new order from the request, persists it, and notifies the customer."""
        order_id = self._id_generator.generate_id()
        items = [
            OrderItem(dto.product_id, dto.product_name, dto.quantity, dto.unit_price)
            for dto in request.items
        ]
        order = Order(order_id, request.customer_id, items)
        order.place()
        self._repository.save(order)
        self._notifier.notify(
            request.customer_id, f"Order {order_id} placed successfully."
        )
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponseDTO:
        """Retrieves an order by id, raising OrderNotFoundException if missing."""
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundException(f"Order {order_id} not found.")
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponseDTO:
        """Cancels an existing order and notifies the customer of the change."""
        order = self._repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundException(f"Order {order_id} not found.")
        order.cancel()
        self._repository.save(order)
        self._notifier.notify(order.customer_id, f"Order {order_id} was cancelled.")
        return self._to_response(order)

    def list_orders(self) -> list:
        """Returns response DTOs for every order currently persisted."""
        return [self._to_response(order) for order in self._repository.list_all()]

    def _to_response(self, order: Order) -> OrderResponseDTO:
        """Converts a domain Order aggregate into an OrderResponseDTO."""
        item_dtos = [
            OrderItemResponseDTO(
                product_id=item.product_id,
                product_name=item.product_name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.subtotal(),
            )
            for item in order.items
        ]
        return OrderResponseDTO(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=item_dtos,
            total_amount=order.total_amount(),
        )