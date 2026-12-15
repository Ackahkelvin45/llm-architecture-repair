"""
Inventory adapter implementing the core-defined inventory port.

properties: stateful
"""


class WarehouseInventory:
    """
    In-memory inventory adapter used to reserve stock.

    properties: stateful
    """

    def __init__(self, stock: dict):
        self._stock = dict(stock)

    def reserve(self, item: str, quantity: int) -> bool:
        """Decrement stock when enough is available."""
        available = self._stock.get(item, 0)
        if available < quantity:
            return False
        self._stock[item] = available - quantity
        return True