from domain_entity import Order, OrderItem, Customer
from domain_exceptions import InsufficientStockError
from domain_value_objects import Money
from application_dto import PlaceOrderResponse


class OrderService:
    """Application service orchestrating the order placement use case and related workflows."""

    def __init__(self, order_repository, inventory, notifier, id_generator):
        self._orders = order_repository
        self._inventory = inventory
        self._notifier = notifier
        self._ids = id_generator

    def place_order(self, request):
        customer = Customer(request.customer_id, request.customer_name, request.customer_email)
        order_id = self._ids.next_id()
        order = Order(order_id, customer)

        for item_req in request.items:
            has_stock = self._inventory.check_stock(item_req.product_id, item_req.quantity)
            if not has_stock:
                raise InsufficientStockError(item_req.product_id, item_req.quantity, 0)
            price = Money(item_req.unit_price, item_req.currency)
            order.add_item(OrderItem(item_req.product_id, item_req.quantity, price))

        for item_req in request.items:
            self._inventory.reserve_stock(item_req.product_id, item_req.quantity)

        order.confirm()
        self._orders.save(order)
        self._notifier.notify_order_placed(order)

        total = order.total()
        return PlaceOrderResponse(order.order_id, order.status, total.amount, total.currency)

    def get_order(self, order_id):
        return self._orders.get_by_id(order_id)

    def cancel_order(self, order_id):
        order = self._orders.get_by_id(order_id)
        order.cancel()
        self._orders.save(order)
        return order