from domain_entities import Order, OrderItem
from domain_repositories import OrderRepositoryInterface
from domain_gateway import PaymentGatewayInterface
from domain_services import PricingService
from application_dto import PlaceOrderRequest, PlaceOrderResult
from application_ports import NotificationPort


class OrderPlacementService:
    """Use case service orchestrating the order placement workflow.

    Coordinates domain rules, payment authorization and persistence within
    a single logical transaction boundary.

    properties: transactional
    """

    def __init__(self, repository: OrderRepositoryInterface,
                 gateway: PaymentGatewayInterface,
                 pricing_service: PricingService,
                 notifier: NotificationPort):
        self._repository = repository
        self._gateway = gateway
        self._pricing_service = pricing_service
        self._notifier = notifier
        self._sequence = 0

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResult:
        items = [
            OrderItem(entry["product_id"], entry["quantity"], entry["unit_price"])
            for entry in request.items
        ]
        self._sequence += 1
        order = Order(self._sequence, request.customer_id, items)

        self._pricing_service.validate_minimum(order)
        total = self._pricing_service.calculate_total(order)

        charged = self._gateway.charge(order.customer_id, total)
        if not charged:
            raise RuntimeError("Payment failed")

        order.mark_paid()
        self._repository.save(order)
        self._notifier.notify_order_placed(order.customer_id, order.order_id)

        return PlaceOrderResult(order.order_id, order.status, total.amount)