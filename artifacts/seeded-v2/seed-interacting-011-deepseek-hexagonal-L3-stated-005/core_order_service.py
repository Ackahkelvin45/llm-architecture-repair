"""Application service holding the order placement business logic."""
from core_order import Order, OrderLine, Money, OrderPolicy, OrderRepositoryPort
from ports_order import OrderResult


class PlaceOrderService:
    """properties: stateful
    Orchestrates placing an order using core entities and the repository port.
    """

    def __init__(self, repository: OrderRepositoryPort, policy: OrderPolicy) -> None:
        self._repository = repository
        self._policy = policy

    def handle(self, command) -> OrderResult:
        order = Order(command.order_id, command.customer_id)
        for sku, quantity, price in command.items:
            order.add_line(OrderLine(sku, quantity, Money(price)))
        self._policy.validate(order)
        order.place()
        self._repository.save(order)
        return OrderResult(order.order_id, order.status, order.total().amount)