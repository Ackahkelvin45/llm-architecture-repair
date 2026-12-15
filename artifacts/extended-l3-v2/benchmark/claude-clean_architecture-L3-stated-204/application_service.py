"""Application service module implementing the order placement use case."""

from domain_entities import Order, OrderItem
from domain_value_objects import Money
from domain_services import PricingService, OrderValidationService
from domain_payment_gateway import PaymentGateway
from application_unit_of_work import UnitOfWork


class PlaceOrderRequest:
    """Data transfer object carrying input data required to place an order."""

    def __init__(self, customer_id, items, currency="USD"):
        self.customer_id = customer_id
        self.items = items
        self.currency = currency


class PlaceOrderResponse:
    """Data transfer object carrying the outcome of a place-order use case."""

    def __init__(self, order_id, total_amount, status):
        self.order_id = order_id
        self.total_amount = total_amount
        self.status = status


class OrderPlacementService:
    """Application service orchestrating the order placement use case,
    coordinating domain rules, payment authorization and persistence
    within a single atomic boundary.

    properties: transactional
    """

    def __init__(self, unit_of_work: UnitOfWork, payment_gateway: PaymentGateway,
                 pricing_service: PricingService, validation_service: OrderValidationService):
        self._uow = unit_of_work
        self._payment_gateway = payment_gateway
        self._pricing_service = pricing_service
        self._validation_service = validation_service

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResponse:
        with self._uow:
            order_id = self._uow.orders.next_identity()
            order = Order(order_id, request.customer_id, request.currency)
            for product_id, quantity, price in request.items:
                order.add_item(OrderItem(product_id, quantity, Money(price, request.currency)))

            self._validation_service.validate(order)
            total = self._pricing_service.calculate_total(order)

            charged = self._payment_gateway.charge(request.customer_id, total)
            if not charged:
                self._uow.rollback()
                raise RuntimeError("Payment authorization failed")

            order.mark_paid()
            order.mark_placed()
            self._uow.orders.save(order)
            self._uow.commit()

            return PlaceOrderResponse(order.order_id, total.amount, order.status)