from domain_entity import Order, OrderItem
from domain_value_objects import Money
from domain_repository import OrderRepositoryPort
from domain_gateway import PaymentGatewayPort
from application_dto import PlaceOrderRequest, PlaceOrderResult
from application_exceptions import OrderValidationError, PaymentDeclinedError


class OrderService:
    """Application service orchestrating the order placement use case.

    properties: transactional
    """

    def __init__(self, repository: OrderRepositoryPort, gateway: PaymentGatewayPort):
        self._repository = repository
        self._gateway = gateway

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResult:
        if not request.items:
            raise OrderValidationError("Order must have at least one item")

        order_items = []
        for product_id, quantity, unit_price, currency in request.items:
            money = Money(unit_price, currency)
            order_items.append(OrderItem(product_id, quantity, money))

        order_id = self._repository.next_identity()
        order = Order(order_id, request.customer_id, order_items)
        total = order.total_amount()

        charge_accepted = self._gateway.charge(request.customer_id, total)
        if not charge_accepted:
            order.reject()
            self._repository.save(order)
            raise PaymentDeclinedError("Payment gateway declined the charge")

        order.confirm()
        self._repository.save(order)

        return PlaceOrderResult(order.order_id, order.status, total.amount, total.currency)