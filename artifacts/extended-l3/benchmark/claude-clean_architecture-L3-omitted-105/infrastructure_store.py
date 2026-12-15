class InMemoryDataStore:
    """Simple in-memory data store simulating a database backend."""

    def __init__(self):
        self.orders = {}
        self.products = {}