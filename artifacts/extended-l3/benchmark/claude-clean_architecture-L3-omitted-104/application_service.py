from domain_entity import Order, OrderItem
from domain_exceptions import ProductNotFoundError, InsufficientStockError
from application_dto import OrderResponse, OrderItemResponse
from application_ports import ProductRepositoryPort, OrderRepositoryPort, NotificationPort


class OrderService:
    """Application service implementing the order-placement use case business logic."""

    def __init__(self, product_repository: ProductRepositoryPort,
                 order_repository: OrderRepositoryPort,
                 notification_service: NotificationPort):
        self._products = product_repository
        self._orders = order_repository
        self._notifier = notification_service

    def place_order(self, request):
        order_items = []
        for item_req in request.items:
            product = self._products.get_by_id(item_req.product_id)
            if product is None:
                raise ProductNotFoundError(item_req.product_id)
            if not product.has_sufficient_stock(item_req.quantity):
                raise InsufficientStockError(
                    product.product_id, item_req.quantity, product.stock_quantity
                )
            order_items.append(
                OrderItem(product.product_id, item_req.quantity, product.price)
            )

        order_id = self._orders.next_id()
        order = Order(order_id, request.customer_id, order_items)
        order.confirm()

        for item_req in request.items:
            product = self._products.get_by_id(item_req.product_id)
            product.decrease_stock(item_req.quantity)
            self._products.save(product)

        self._orders.save(order)
        self._notifier.notify_order_placed(
            order.customer_id, order.order_id, order.total.amount
        )

        return self._to_response(order)

    def get_order(self, order_id):
        order = self._orders.get_by_id(order_id)
        if order is None:
            return None
        return self._to_response(order)

    @staticmethod
    def _to_response(order):
        item_responses = [
            OrderItemResponse(
                i.product_id, i.quantity, i.unit_price.amount, i.line_total().amount
            )
            for i in order.items
        ]
        return OrderResponse(
            order.order_id,
            order.customer_id,
            order.status.value,
            order.total.amount,
            item_responses,
        )