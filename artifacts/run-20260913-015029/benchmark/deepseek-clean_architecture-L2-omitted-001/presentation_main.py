"""Composition root: wires layers together and demonstrates the feature."""

from application_service import OrderService
from infrastructure_store import InMemoryOrderStore
from presentation_api import OrderAPI


def main() -> None:
    """Build the object graph and exercise the order placement flow."""
    store = InMemoryOrderStore()
    service = OrderService(store)
    api = OrderAPI(service)

    response = api.place_order(
        {
            "customer_id": "cust-1",
            "items": [
                {"sku": "apple", "quantity": 3, "unit_price": 0.5},
                {"sku": "bread", "quantity": 1, "unit_price": 2.25},
            ],
        }
    )
    print(response)


if __name__ == "__main__":
    main()