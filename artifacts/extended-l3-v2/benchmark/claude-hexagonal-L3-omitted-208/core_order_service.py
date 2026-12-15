"""Core application service that orchestrates the order placement use
case. It depends only on ports (abstract interfaces), never on concrete
adapters, keeping the hexagon's dependency rule intact."""

import uuid
from typing import List, Dict, Optional
from core_domain import Order, OrderItem
from core_exceptions import (
    ProductNotFoundError,
    CustomerNotFoundError,
    InsufficientStockError,
    PaymentFailedError,
)
from core_pricing import PricingCalculator
from ports_repositories import ProductRepository, OrderRepository, CustomerRepository
from ports_notifications import NotificationPort
from ports_payment import PaymentPort


class OrderService:
    """Core application service holding the business logic for placing
    customer orders, coordinating repositories, payment and notification
    ports."""

    def __init__(
        self,
        product_repo: ProductRepository,
        order_repo: OrderRepository,
        customer_repo: CustomerRepository,
        payment_port: PaymentPort,
        notification_port: NotificationPort,
        pricing_calculator: Optional[PricingCalculator] = None,
    ):
        self._products = product_repo
        self._orders = order_repo
        self._customers = customer_repo
        self._payment = payment_port
        self._notifier = notification_port
        self._pricing = pricing_calculator or PricingCalculator()

    def place_order(self, customer_id: str, requested_items: Dict[str, int]) -> Order:
        """Place a new order for a customer given a mapping of product id
        to requested quantity. Validates stock, charges payment, updates
        inventory and sends notifications."""
        customer = self._customers.get_by_id(customer_id)
        if customer is None:
            raise CustomerNotFoundError(f"Customer {customer_id} not found")

        order_items: List[OrderItem] = []
        for product_id, quantity in requested_items.items():
            product = self._products.get_by_id(product_id)
            if product is None:
                raise ProductNotFoundError(f"Product {product_id} not found")
            if product.stock_quantity < quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for product {product_id}"
                )
            order_items.append(
                OrderItem(
                    product_id=product_id,
                    quantity=quantity,
                    unit_price=product.unit_price,
                )
            )

        total = self._pricing.calculate_total(order_items)
        order = Order(
            order_id=str(uuid.uuid4()),
            customer_id=customer_id,
            items=order_items,
            total_amount=total,
        )

        payment_success = self._payment.charge(customer_id, total)
        if not payment_success:
            order.mark_rejected()
            self._orders.save(order)
            self._notifier.notify_order_rejected(order, "payment failed")
            raise PaymentFailedError("Payment could not be processed")

        for item in order_items:
            product = self._products.get_by_id(item.product_id)
            product.stock_quantity -= item.quantity
            self._products.save(product)

        order.mark_confirmed()
        self._orders.save(order)
        self._notifier.notify_order_confirmed(order)
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        """Retrieve a previously placed order by its identifier."""
        return self._orders.get_by_id(order_id)