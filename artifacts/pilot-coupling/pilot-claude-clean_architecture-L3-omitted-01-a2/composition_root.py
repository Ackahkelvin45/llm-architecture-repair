from infrastructure_repository import InMemoryOrderRepository
from infrastructure_id_generator import SequentialIdGenerator
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderApiController
from presentation_cli import OrderCli


def build_order_service() -> OrderService:
    """Wires infrastructure adapters into an OrderService instance."""
    repository = InMemoryOrderRepository()
    id_generator = SequentialIdGenerator()
    notifier = ConsoleNotificationService()
    return OrderService(repository, id_generator, notifier)


def build_api_controller() -> OrderApiController:
    """Builds an OrderApiController wired with a fresh OrderService."""
    return OrderApiController(build_order_service())


def build_cli() -> OrderCli:
    """Builds an OrderCli wired with a fresh OrderApiController."""
    return OrderCli(build_api_controller())


def main() -> None:
    """Demonstrates the order placement feature end to end via the CLI."""
    cli = build_cli()

    cli.place_order(
        "cust-1",
        [
            {"product_id": "p1", "product_name": "Widget", "quantity": 2, "unit_price": 9.99},
            {"product_id": "p2", "product_name": "Gadget", "quantity": 1, "unit_price": 19.99},
        ],
    )
    cli.get_order("ORD-000001")
    cli.list_orders()
    cli.cancel_order("ORD-000001")
    cli.get_order("ORD-000001")


if __name__ == "__main__":
    main()