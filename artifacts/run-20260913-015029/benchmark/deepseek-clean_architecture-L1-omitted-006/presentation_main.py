"""Composition root / entry point wiring all Clean Architecture layers."""

from application_service import OrderPlacementService
from domain_entity import Product
from infrastructure_store import InMemoryOrderRepository, InMemoryProductCatalog
from presentation_api import OrderApi


class ApplicationBootstrap:
    """Assembles dependencies and exposes a ready-to-use API facade."""

    def build_api(self) -> OrderApi:
        """Create the object graph and return a configured ``OrderApi``.

        Returns:
            An ``OrderApi`` with its service, repository and catalogue wired.
        """
        catalog = InMemoryProductCatalog()
        catalog.add(Product(sku="WIDGET-1", name="Widget", price=9.99, stock=100))
        catalog.add(Product(sku="GADGET-2", name="Gadget", price=19.50, stock=5))

        orders = InMemoryOrderRepository()
        service = OrderPlacementService(orders=orders, catalog=catalog)
        return OrderApi(service=service)


def main() -> None:
    """Run a short demonstration of the wired application."""
    api = ApplicationBootstrap().build_api()

    response = api.place_order(customer_id="C-100", sku="WIDGET-1", quantity=3)
    print("placed:", response)

    fetched = api.get_order(response["order_id"])
    print("fetched:", fetched)

    missing = api.get_order("does-not-exist")
    print("missing:", missing)


if __name__ == "__main__":
    main()