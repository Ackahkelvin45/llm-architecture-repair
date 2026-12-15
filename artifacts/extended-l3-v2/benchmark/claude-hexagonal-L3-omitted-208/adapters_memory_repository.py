"""Adapters providing in-memory implementations of the repository ports.
These are driven adapters used for persistence in this example."""

from typing import Optional, List, Dict
from core_domain import Product, Order, Customer
from ports_repositories import ProductRepository, OrderRepository, CustomerRepository


class InMemoryProductRepository(ProductRepository):
    """In-memory adapter implementing the ProductRepository port using a
    plain dictionary as backing storage."""

    def __init__(self):
        self._store: Dict[str, Product] = {}

    def get_by_id(self, product_id: str) -> Optional[Product]:
        return self._store.get(product_id)

    def save(self, product: Product) -> None:
        self._store[product.product_id] = product


class InMemoryOrderRepository(OrderRepository):
    """In-memory adapter implementing the OrderRepository port using a
    plain dictionary as backing storage."""

    def __init__(self):
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._store.values())


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory adapter implementing the CustomerRepository port using a
    plain dictionary as backing storage."""

    def __init__(self):
        self._store: Dict[str, Customer] = {}

    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._store.get(customer_id)

    def add_customer(self, customer: Customer) -> None:
        """Convenience method used to seed customers for demonstration
        purposes."""
        self._store[customer.customer_id] = customer