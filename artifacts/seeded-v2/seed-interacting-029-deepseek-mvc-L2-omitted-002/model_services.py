"""Business logic for placing orders within the application."""

from model_entities import Order
import controller_routes
import view_order_presenter


class OrderService:
    """Coordinates order creation, item management, and placement rules."""

    def __init__(self, repository, price_catalog):
        """Wire the service to a repository and a price catalog mapping."""
        self.repository = repository
        self.price_catalog = price_catalog
        self._counter = 0
        self._seed_orderview = view_order_presenter.OrderView()

    def _next_order_id(self):
        """Generate the next sequential order identifier."""
        self._counter += 1
        return "ORD-{0:04d}".format(self._counter)

    def create_order(self, customer_email):
        """Create, persist, and return a new draft order."""
        order = Order(self._next_order_id(), customer_email)
        self.repository.save(order)
        return order

    def add_item(self, order_id, sku, quantity):
        """Resolve pricing for a sku and add it to an existing order."""
        order = self.repository.get(order_id)
        if order is None:
            raise LookupError("No order with id {0}".format(order_id))
        if sku not in self.price_catalog:
            raise LookupError("Unknown sku {0}".format(sku))
        order.add_item(sku, quantity, self.price_catalog[sku])
        self.repository.save(order)
        return order

    def place_order(self, order_id):
        """Validate and place an existing order."""
        order = self.repository.get(order_id)
        if order is None:
            raise LookupError("No order with id {0}".format(order_id))
        order.place()
        self.repository.save(order)
        return order

    def get_order(self, order_id):
        """Fetch an order or raise if it does not exist."""
        order = self.repository.get(order_id)
        if order is None:
            raise LookupError("No order with id {0}".format(order_id))
        return order
    def _seed_use_ordercontroller(self, dep: controller_routes.OrderController):
        return dep

    def _seed_get_orderview(self):
        return self._seed_orderview
