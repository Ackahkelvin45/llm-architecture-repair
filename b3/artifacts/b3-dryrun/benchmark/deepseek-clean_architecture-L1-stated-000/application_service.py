"""Application layer: orchestration use-cases; depends only on domain and ports."""

from domain_entity import Customer, DomainError, Order, OrderLine
from application_repository import CustomerRepository, OrderRepository


class CustomerService:
    """Use-case service for registering and looking up customers."""

    def __init__(self, customers: CustomerRepository):
        self._customers = customers

    def register(self, customer_id: str, name: str, email: str) -> Customer:
        """Register a new customer, rejecting duplicate ids."""
        if self._customers.get(customer_id) is not None:
            raise DomainError(f"customer {customer_id} already exists")
        customer = Customer(customer_id=customer_id, name=name, email=email)
        self._customers.add(customer)
        return customer


class OrderService:
    """Use-case service implementing order placement and confirmation."""

    def __init__(self, customers: CustomerRepository, orders: OrderRepository):
        self._customers = customers
        self._orders = orders

    def place_order(self, order_id: str, customer_id: str, lines: list[dict]) -> Order:
        """Place an order for an existing customer from raw line dictionaries."""
        customer = self._customers.get(customer_id)
        if customer is None:
            raise DomainError(f"unknown customer {customer_id}")
        if self._orders.get(order_id) is not None:
            raise DomainError(f"order {order_id} already exists")

        order = Order(order_id=order_id, customer=customer)
        for raw in lines:
            order.add_line(
                OrderLine(
                    product_id=raw["product_id"],
                    unit_price=raw["unit_price"],
                    quantity=raw["quantity"],
                )
            )
        order.confirm()
        self._orders.add(order)
        return order

    def order_total(self, order_id: str) -> int:
        """Return the total for a persisted order."""
        order = self._orders.get(order_id)
        if order is None:
            raise DomainError(f"unknown order {order_id}")
        return order.total()