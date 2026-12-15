"""Composition root that wires the model, view and controller together."""

from controller_order_controller import OrderController
from model_order_service import OrderService
from model_repository import OrderRepository
from view_order_view import OrderView


def build_order_controller() -> OrderController:
    """Construct an OrderController with its collaborators wired up."""
    repository = OrderRepository()
    service = OrderService(repository)
    view = OrderView()
    return OrderController(service, view)


def main() -> None:
    """Run a small demonstration of the order placement flow."""
    controller = build_order_controller()

    response = controller.create_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "P-1", "quantity": 2, "unit_price": 9.99},
                {"product_id": "P-2", "quantity": 1, "unit_price": 24.50},
            ],
        }
    )
    print(response)

    fetched = controller.get_order({"order_id": response["order_id"]})
    print(fetched)


if __name__ == "__main__":
    main()