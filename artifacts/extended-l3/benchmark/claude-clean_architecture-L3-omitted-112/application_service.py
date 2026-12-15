"""Application services orchestrating domain logic to fulfil use cases."""
from decimal import Decimal

from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_repository import OrderRepository, CustomerRepository
from domain_exceptions import OrderNotFoundError, CustomerNotFoundError
from application_interfaces import NotificationService, IdGenerator
from application_dto import (
    PlaceOrderRequestDTO,
    OrderResponseDTO,
    OrderItemResponseDTO,
)


class OrderService:
    """Business logic for placing, retrieving and cancelling customer orders."""

    def __init__(
        self,
        order_repository: OrderRepository,
        customer_repository: CustomerRepository,
        notification_service: NotificationService,
        id_generator: IdGenerator,
    ):
        self._order_repository = order_repository
        self._customer_repository = customer_repository
        self._notification_service = notification_service
        self._id_generator = id_generator

    def place_order(self, request: PlaceOrderRequestDTO) -> OrderResponseDTO:
        customer = self._customer_repository.get_by_id(request.customer_id)
        if customer is None:
            raise CustomerNotFoundError(
                f"Customer {request.customer_id} does not exist"
            )

        order_id = self._id_generator.next_id("order")
        order = Order(order_id=order_id, customer=customer, currency=request.currency)

        for item_dto in request.items:
            unit_price = Money(Decimal(item_dto.unit_price), request.currency)
            order.add_item(
                OrderItem(
                    product_id=item_dto.product_id,
                    name=item_dto.name,
                    unit_price=unit_price,
                    quantity=item_dto.quantity,
                )
            )

        order.confirm()
        self._order_repository.save(order)
        self._notification_service.notify_order_placed(order)
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponseDTO:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} does not exist")
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponseDTO:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} does not exist")
        order.cancel()
        self._order_repository.save(order)
        self._notification_service.notify_order_cancelled(order)
        return self._to_response(order)

    @staticmethod
    def _to_response(order: Order) -> OrderResponseDTO:
        items = [
            OrderItemResponseDTO(
                product_id=item.product_id,
                name=item.name,
                unit_price=str(item.unit_price.amount),
                quantity=item.quantity,
                subtotal=str(item.subtotal().amount),
            )
            for item in order.items
        ]
        return OrderResponseDTO(
            order_id=order.order_id,
            customer_id=order.customer.customer_id,
            status=order.status.value,
            currency=order.currency,
            total=str(order.total().amount),
            items=items,
        )