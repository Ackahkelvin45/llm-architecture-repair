"""Application layer: use-case orchestration for order placement."""
from domain_entity import Order, OrderItem
from domain_exceptions import ProductNotFoundError, OrderNotFoundError, InvalidOrderDataError
from application_dto import OrderResponse, OrderItemResponse


class OrderService:
    """Coordinates domain entities and repositories to implement order use cases."""

    def __init__(self, order_repository, product_repository, id_generator):
        self._orders = order_repository
        self._products = product_repository
        self._ids = id_generator

    def place_order(self, request):
        """Validate a PlaceOrderRequest, reserve stock, persist and return an OrderResponse."""
        if not request.items:
            raise InvalidOrderDataError("Cannot place an order with no items")

        order_items = []
        for item_request in request.items:
            product = self._products.get_by_id(item_request.product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {item_request.product_id} not found")
            product.reserve(item_request.quantity)
            self._products.save(product)
            order_items.append(
                OrderItem(product.product_id, item_request.quantity, product.unit_price)
            )

        order_id = self._ids.next_id()
        order = Order(order_id, request.customer_id, order_items)
        self._orders.save(order)
        return self._to_response(order)

    def get_order(self, order_id):
        """Retrieve an existing order as an OrderResponse."""
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._to_response(order)

    def pay_order(self, order_id):
        """Transition an order to PAID status."""
        order = self._require_order(order_id)
        order.mark_paid()
        self._orders.save(order)
        return self._to_response(order)

    def cancel_order(self, order_id):
        """Cancel an order and release any reserved stock back to inventory."""
        order = self._require_order(order_id)
        order.cancel()
        for item in order.items:
            product = self._products.get_by_id(item.product_id)
            if product is not None:
                product.release(item.quantity)
                self._products.save(product)
        self._orders.save(order)
        return self._to_response(order)

    def _require_order(self, order_id):
        order = self._orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    @staticmethod
    def _to_response(order):
        item_responses = [
            OrderItemResponse(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price.amount,
                line_total=item.line_total().amount,
            )
            for item in order.items
        ]
        return OrderResponse(
            order_id=order.order_id,
            customer_id=order.customer_id,
            status=order.status.value,
            items=item_responses,
            total=order.total().amount,
        )