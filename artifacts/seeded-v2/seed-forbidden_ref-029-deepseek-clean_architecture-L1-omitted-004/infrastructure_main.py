"""Infrastructure layer: composition root that wires the layers together."""

from application_service import OrderService
from infrastructure_store import InMemoryOrderStore
from presentation_api import OrderController


class Application:
    """Composition root assembling repositories, services, and controllers."""

    def __init__(self) -> None:
        store = InMemoryOrderStore()
        service = OrderService(store)
        self.controller = OrderController(service)


def main() -> None:
    """Run a small end-to-end demonstration of the order flow."""
    app = Application()
    controller = app.controller

    print(controller.create_order({"order_id": "O1", "customer_id": "C1"}))
    print(controller.add_item(
        {"order_id": "O1", "product_id": "P1", "quantity": 2, "unit_price": 9.5}
    ))
    print(controller.add_item(
        {"order_id": "O1", "product_id": "P2", "quantity": 1, "unit_price": 4.0}
    ))
    print(controller.place_order({"order_id": "O1"}))
    print(controller.add_item(
        {"order_id": "O1", "product_id": "P3", "quantity": 1, "unit_price": 1.0}
    ))


if __name__ == "__main__":
    main()