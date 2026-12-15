from domain_entity import Order, OrderItem
from domain_exceptions import EntityNotFoundError
from application_dto import PlaceOrderResponse


class OrderService:
    """Application service coordinating the order placement use case."""

    def __init__(self, order_repository, customer_repository, product_repository,
                 payment_gateway, notification_service):
        self._orders = order_repository
        self._customers = customer_repository
        self._products = product_repository
        self._payments = payment_gateway
        self._notifier = notification_service

    def place_order(self, request):
        request.validate()

        customer = self._customers.get(request.customer_id)
        if customer is None:
            raise EntityNotFoundError(f"Customer {request.customer_id} not found")

        order = Order(self._orders.next_id(), customer)

        for item_req in request.items:
            product = self._products.get(item_req.product_id)
            if product is None:
                raise EntityNotFoundError(f"Product {item_req.product_id} not found")
            product.reserve_stock(item_req.quantity)
            self._products.save(product)
            order.add_item(OrderItem(product, item_req.quantity))

        total = order.total()
        self._payments.charge(customer, total)
        order.mark_paid()
        self._orders.save(order)
        self._notifier.notify_order_placed(customer, order)

        return PlaceOrderResponse(order.order_id, order.status, total.amount, total.currency)

    def get_order_status(self, order_id):
        order = self._orders.get(order_id)
        if order is None:
            raise EntityNotFoundError(f"Order {order_id} not found")
        return order.status