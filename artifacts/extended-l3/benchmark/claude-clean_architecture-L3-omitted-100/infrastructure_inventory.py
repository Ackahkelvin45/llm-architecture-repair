from application_ports import InventoryPort


class InMemoryInventoryService(InventoryPort):
    """In-memory implementation of inventory checking and reservation."""

    def __init__(self, initial_stock=None):
        self._stock = dict(initial_stock or {})

    def check_stock(self, product_id, quantity):
        return self._stock.get(product_id, 0) >= quantity

    def reserve_stock(self, product_id, quantity):
        available = self._stock.get(product_id, 0)
        if available < quantity:
            raise ValueError("Cannot reserve more stock than is available")
        self._stock[product_id] = available - quantity