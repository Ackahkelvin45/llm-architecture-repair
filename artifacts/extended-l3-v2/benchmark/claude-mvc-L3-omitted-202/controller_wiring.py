"""Composition root: factory functions that wire model, controller, and view objects together."""

from model_repository import (
    InMemoryUserRepository,
    InMemoryProductRepository,
    InMemoryOrderRepository,
)
from model_entities import Product
from controller_user_service import UserService
from controller_order_service import OrderService
from controller_user_controller import UserController
from controller_order_controller import OrderController
from view_console import ConsoleView
from view_json import JsonView


def create_repositories():
    """Factory function creating a fresh set of in-memory repositories."""
    return InMemoryUserRepository(), InMemoryProductRepository(), InMemoryOrderRepository()


def seed_products(product_repo):
    """Factory helper populating the product catalogue with sample data."""
    product_repo.add(Product(1, "Widget", 9.99, 100))
    product_repo.add(Product(2, "Gadget", 19.99, 50))
    product_repo.add(Product(3, "Gizmo", 29.99, 25))


def create_app(view_kind="console"):
    """Composition root wiring repositories, services, controllers, and a view together."""
    user_repo, product_repo, order_repo = create_repositories()
    seed_products(product_repo)

    view = ConsoleView() if view_kind == "console" else JsonView()

    user_service = UserService(user_repo)
    order_service = OrderService(order_repo, product_repo, user_repo)

    user_controller = UserController(user_service, view)
    order_controller = OrderController(order_service, view)

    return {
        "user_controller": user_controller,
        "order_controller": order_controller,
        "view": view,
    }


if __name__ == "__main__":
    app = create_app(view_kind="console")
    uc = app["user_controller"]
    oc = app["order_controller"]

    uc.handle_register({"username": "alice", "email": "alice@example.com"})
    oc.handle_place_order({
        "user_id": 1,
        "items": [
            {"product_id": 1, "quantity": 2},
            {"product_id": 2, "quantity": 1},
        ],
    })
    oc.handle_list_orders({"user_id": 1})