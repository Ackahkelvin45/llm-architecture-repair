from core_domain import Order, OrderItem
from core_exceptions import OrderNotFoundError, PaymentFailedError
from core_validation import OrderValidator
from ports_order_repository import OrderRepositoryPort
from ports_payment_gateway import PaymentGatewayPort
from ports_notification import NotificationPort


class OrderService:
    """Application service coordinating order placement using injected ports.

    This class contains the core business logic of the feature and only
    depends on abstract ports, never on concrete adapters, which keeps the
    hexagon's core isolated from infrastructure concerns.
    """

    def __init__(self, repository: OrderRepositoryPort, payment_gateway: PaymentGatewayPort,
                 notifier: NotificationPort, validator: OrderValidator = None):
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier
        self._validator = validator or OrderValidator()

    def place_order(self, customer_id, items):
        self._validator.validate(customer_id, items)
        order_items = [OrderItem(i["product_id"], i["unit_price"], i["quantity"]) for i in items]
        order_id = self._repository.next_identity()
        order = Order(order_id, customer_id, order_items)

        try:
            self._payment_gateway.charge(customer_id, order.total_amount())
        except PaymentFailedError:
            order.mark_failed()
            self._repository.save(order)
            raise

        order.mark_paid()
        order.mark_confirmed()
        self._repository.save(order)
        self._notifier.send_confirmation(customer_id, order)
        return order

    def get_order(self, order_id):
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} was not found.")
        return order