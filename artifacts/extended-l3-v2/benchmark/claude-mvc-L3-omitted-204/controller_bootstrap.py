"""Composition root wiring model, view and controller layers together."""

from model_repository import (
    InMemoryUserRepository,
    InMemoryProductRepository,
    InMemoryOrderRepository,
)
from model_service import UserService, OrderService
from view_console import ConsoleView
from view_json import JsonView
from controller_user import UserController
from controller_order import OrderController
from controller_router import RequestRouter


def build_application(use_json_view=False):
    """Factory function assembling repositories, services, views, controllers and router."""
    user_repo = InMemoryUserRepository()
    product_repo = InMemoryProductRepository()
    order_repo = InMemoryOrderRepository()

    user_service = UserService(user_repo)
    order_service = OrderService(user_repo, product_repo, order_repo)

    view = JsonView() if use_json_view else ConsoleView()

    user_controller = UserController(user_service, view)
    order_controller = OrderController(order_service, view)

    router = RequestRouter(user_controller, order_controller)

    return {
        "router": router,
        "user_repo": user_repo,
        "product_repo": product_repo,
        "order_repo": order_repo,
    }


def seed_catalog(product_repo):
    """Populate the product repository with demo data."""
    product_repo.add("Widget", 9.99, 100)
    product_repo.add("Gadget", 19.99, 50)
    product_repo.add("Gizmo", 4.99, 200)


def run_demo():
    """Run a short end-to-end demonstration of the MVC flow."""
    app = build_application(use_json_view=False)
    router = app["router"]
    seed_catalog(app["product_repo"])

    print(router.dispatch("register_user", {"username": "alice", "email": "alice@example.com", "balance": 100.0}))
    print()
    print(router.dispatch("place_order", {"user_id": 1, "items": [{"product_id": 1, "quantity": 2}, {"product_id": 3, "quantity": 1}]}))
    print()
    print(router.dispatch("show_order", {"order_id": 1}))
    print()
    print(router.dispatch("place_order", {"user_id": 1, "items": [{"product_id": 2, "quantity": 100}]}))


if __name__ == "__main__":
    run_demo()