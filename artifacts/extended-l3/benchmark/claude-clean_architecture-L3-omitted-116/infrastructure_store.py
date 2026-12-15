class InMemoryDataStore:
    """Simple in-memory data storage shared by infrastructure repositories."""

    def __init__(self):
        self.orders = {}
        self.products = {}
        self.customers = {}
        self._order_counter = 0

    def generate_order_id(self):
        self._order_counter += 1
        return f"ORD-{self._order_counter:05d}"