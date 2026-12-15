"""Composition root wiring model, controller, and view together."""

from model_repository import OrderRepository
from model_services import OrderService
from controller_routes import OrderController
from view_order_presenter import OrderView


def build_application():
    """Construct the wired controller, service, and view bundle."""
    catalog = {"WIDGET-1": 9.99, "GADGET-2": 24.50, "GIZMO-3": 3.75}
    repository = OrderRepository()
    service = OrderService(repository, catalog)
    controller = OrderController(service)
    view = OrderView()
    return controller, view


def main():
    """Run a short demonstration of the wired application."""
    controller, view = build_application()

    created = controller.create({"customer_email": "ada@example.com"})
    print(view.render(created))
    order_id = created["body"]["order_id"]

    print(view.render(controller.add_item(order_id, {"sku": "WIDGET-1", "quantity": 2})))
    print(view.render(controller.add_item(order_id, {"sku": "GIZMO-3", "quantity": 5})))
    print(view.render(controller.place(order_id)))
    print(view.render(controller.show(order_id)))


if __name__ == "__main__":
    main()