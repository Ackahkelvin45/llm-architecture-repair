from domain_entity import Order, OrderItem
from domain_exceptions import OrderNotFoundError, ProductNotFoundError
from application_dto import PlaceOrderRequest, OrderResponse, OrderItemResponse
from application_interfaces import IdGenerator, NotificationGateway
from domain_repository import OrderRepository, ProductRepository


class OrderService:
    """Application service orchestrating the order placement business workflow."""

    def __init__(self, order_repo: OrderRepository, product_repo: ProductRepository,
                 id_generator: IdGenerator, notifier: NotificationGateway):
        self._order_repo = order_repo
        self._product_repo = product_repo
        self._id_generator = id_generator
        self._notifier = notifier

    def place_order(self, request: PlaceOrderRequest) -> OrderResponse:
        order_items = []
        for line in request.items:
            product = self._product_repo.get(line.product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {line.product_id} not found")
            product.reserve(line.quantity)
            order_items.append(
                OrderItem(product.product_id, product.name, product.unit_price, line.quantity)
            )
            self._product_repo.save(product)

        order_id = self._id_generator.next_id()
        order = Order(order_id, request.customer_id, order_items)
        order.confirm()
        self._order_repo.save(order)
        self._notifier.notify_order_placed(order)
        return self._to_response(order)

    def cancel_order(self, order_id: str) -> OrderResponse:
        order = self._order_repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order.cancel()
        for item in order.items:
            product = self._product_repo.get(item.product_id)
            if product:
                product.release(item.quantity)
                self._product_repo.save(product)
        self._order_repo.save(order)
        self._notifier.notify_order_cancelled(order)
        return self._to_response(order)

    def get_order(self, order_id: str) -> OrderResponse:
        order = self._order_repo.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def _to_response(self, order) -> OrderResponse:
        total = order.total()
        item_responses = [
            OrderItemResponse(
                product_id=i.product_id,
                product_name=i.product_name,
                unit_price=i.unit_price.amount,
                quantity=i.quantity,
                line_total=i.line_total().amount,
            )
            for i in order.items
        ]
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=item_responses,
            total_amount=total.amount,
            currency=total.currency,
        )