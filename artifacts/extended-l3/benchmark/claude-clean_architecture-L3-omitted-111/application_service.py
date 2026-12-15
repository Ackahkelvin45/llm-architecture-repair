from domain_entity import Order, Customer, OrderItem
from domain_services import PricingService
from domain_exceptions import ProductNotFoundError, PaymentFailedError
from application_ports import (
    OrderRepositoryPort,
    ProductRepositoryPort,
    PaymentGatewayPort,
    NotificationPort,
)
from application_dto import PlaceOrderRequest, PlaceOrderResponse


class OrderService:
    """Application service orchestrating the order placement use case.

    This class contains the core business workflow: validate items, price the
    order, charge payment and persist/notify on success, all coordinated
    through injected ports so it never depends on infrastructure directly.
    """

    def __init__(
        self,
        order_repo: OrderRepositoryPort,
        product_repo: ProductRepositoryPort,
        payment_gateway: PaymentGatewayPort,
        notifier: NotificationPort,
        pricing_service: PricingService,
    ):
        self._order_repo = order_repo
        self._product_repo = product_repo
        self._payment_gateway = payment_gateway
        self._notifier = notifier
        self._pricing_service = pricing_service

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        customer = Customer(request.customer_id, request.customer_name, request.customer_email)
        order = Order(request.order_id, customer)

        for item_req in request.items:
            product = self._product_repo.get_by_id(item_req.product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {item_req.product_id} not found")
            order.add_item(OrderItem(product, item_req.quantity))

        total = self._pricing_service.calculate_total_with_discount(order)

        charged = self._payment_gateway.charge(customer.customer_id, total)
        if not charged:
            order.cancel()
            self._order_repo.save(order)
            raise PaymentFailedError(f"Payment failed for order {order.order_id}")

        order.mark_paid()
        self._order_repo.save(order)
        self._notifier.notify_order_confirmed(order)

        return PlaceOrderResponse(
            order_id=order.order_id,
            status=order.status.value,
            total_amount=total.amount,
            currency=total.currency,
        )

    def get_order_status(self, order_id: str) -> str:
        order = self._order_repo.get_by_id(order_id)
        if order is None:
            raise ValueError(f"Order {order_id} not found")
        return order.status.value