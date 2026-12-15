from typing import Dict, List, Optional

from domain_repositories import OrderRepository, ProductRepository
from domain_entities import Order
from domain_value_objects import Money
from domain_exceptions import InsufficientStockError


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of OrderRepository, suitable for tests/demos."""

    def __init__(self):
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def list_by_customer(self, customer_id: str) -> List[Order]:
        return [o for o in self._store.values() if o.customer_id == customer_id]


class InMemoryProductRepository(ProductRepository):
    """In-memory implementation of ProductRepository backed by a simple dict catalog."""

    def __init__(self, catalog=None):
        self._stock: Dict[str, int] = {}
        self._prices: Dict[str, Money] = {}
        if catalog:
            for product_id, (stock, price) in catalog.items():
                self._stock[product_id] = stock
                self._prices[product_id] = price

    def get_stock(self, product_id: str) -> int:
        return self._stock.get(product_id, 0)

    def reserve_stock(self, product_id: str, quantity: int) -> None:
        current = self._stock.get(product_id, 0)
        if current < quantity:
            raise InsufficientStockError(f"Cannot reserve {quantity} of {product_id}")
        self._stock[product_id] = current - quantity

    def get_price(self, product_id: str) -> Money:
        return self._prices.get(product_id, Money(0.0))