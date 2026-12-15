from domain_entity import Order, OrderItem
from domain_repository import OrderRepositoryInterface, ProductRepositoryInterface
from domain_exceptions import OrderNotFoundError, ProductNotFoundError
from application_dto import CreateOrderRequestDTO, OrderResponseDTO, OrderItemResponseDTO


class OrderService:
    """Application service orchestrating order placement business logic."""

    def __init__(
        self,
        order_repository: OrderRepositoryInterface,
        product_repository: ProductRepositoryInterface,
    ):
        self._order_repository = order_repository
        self._product_repository = product_repository

    def place_order(self, request: CreateOrderRequestDTO) -> OrderResponseDTO:
        order = Order(customer_id=request.customer_id)
        for item_request in request.items:
            product = self._product_repository.get_by_id(item_request.product_id)
            if product is None:
                raise ProductNotFoundError(
                    f"Product {item_request.product_id} not found"
                )
            product.reserve_stock(item_request.quantity)
            order_item = OrderItem(
                product_id=product.product_id,
                product_name=product.name,
                unit_price=product.price,
                quantity=item_request.quantity,
            )
            order.add_item(order_item)
            self._product_repository.save(product)

        order.confirm()
        self._order_repository.save(order)
        return self._to_response_dto(order)

    def get_order(self, order_id: str) -> OrderResponseDTO:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response_dto(order)

    def cancel_order(self, order_id: str) -> OrderResponseDTO:
        order = self._order_repository.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        self._order_repository.save(order)
        return self._to_response_dto(order)

    @staticmethod
    def _to_response_dto(order) -> OrderResponseDTO:
        item_dtos = [
            OrderItemResponseDTO(
                product_id=item.product_id,
                product_name=item.product_name,
                unit_price=str(item.unit_price.amount),
                quantity=item.quantity,
                subtotal=str(item.subtotal().amount),
            )
            for item in order.items
        ]
        return OrderResponseDTO(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=item_dtos,
            total=str(order.total().amount),
        )