"""Composition root: wires model, controller and view components together."""

from model_repository import (
    InMemoryUserRepository,
    InMemoryProductRepository,
    InMemoryOrderRepository,
)
from model_events import OrderEventLog
from controller_user_service import UserService
from controller_order_service import OrderService
from controller_user_controller import UserController
from controller_order_controller import OrderController
from controller_dispatcher import Dispatcher
from view_console_view import ConsoleView
from view_json_view import JSONView


def build_repositories():
    """Factory returning a fresh set of in-memory repositories."""
    return {
        "users": InMemoryUserRepository(),
        "products": InMemoryProductRepository(),
        "orders": InMemoryOrderRepository(),
        "events": OrderEventLog(),
    }


def build_services(repos):
    """Factory returning service objects wired to the given repositories."""
    user_service = UserService(repos["users"])
    order_service = OrderService(
        repos["orders"], repos["products"], repos["users"], repos["events"]
    )
    return {"user_service": user_service, "order_service": order_service}


def build_controllers(services, view):
    """Factory returning controllers wired to services and a rendering view."""
    user_controller = UserController(services["user_service"], view)
    order_controller = OrderController(services["order_service"], view)
    return {"user_controller": user_controller, "order_controller": order_controller}


def build_dispatcher(controllers):
    """Factory returning a Dispatcher wired to the given controllers."""
    return Dispatcher(controllers["user_controller"], controllers["order_controller"])


def build_application(view=None):
    """Builds the full application stack and returns (dispatcher, repos)."""
    view = view or ConsoleView()
    repos = build_repositories()
    services = build_services(repos)
    controllers = build_controllers(services, view)
    dispatcher = build_dispatcher(controllers)
    return dispatcher, repos


def _demo():
    dispatcher, repos = build_application(view=ConsoleView())

    repos["products"].add(product_id=1, name="Keyboard", price=49.99, stock=10)
    repos["products"].add(product_id=2, name="Mouse", price=19.99, stock=5)

    print(dispatcher.dispatch(
        "register_user", {"username": "alice", "email": "alice@example.com"}
    ))
    print(dispatcher.dispatch(
        "place_order", {"user_id": 1, "items": [(1, 2), (2, 1)]}
    ))
    print(dispatcher.dispatch("get_order", {"order_id": 1}))
    print(dispatcher.dispatch("cancel_order", {"order_id": 1}))
    print(dispatcher.dispatch("get_order", {"order_id": 1}))

    json_dispatcher, json_repos = build_application(view=JSONView())
    json_repos["products"].add(product_id=1, name="Monitor", price=199.99, stock=3)
    print(json_dispatcher.dispatch(
        "register_user", {"username": "bob", "email": "bob@example.com"}
    ))
    print(json_dispatcher.dispatch(
        "place_order", {"user_id": 1, "items": [(1, 1)]}
    ))


if __name__ == "__main__":
    _demo()