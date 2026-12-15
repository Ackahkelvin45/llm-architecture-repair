"""Composition root: wires model, view and controller layers together."""

from model_repository import UserRepository, ProductRepository, OrderRepository
from model_validators import UserValidator, OrderValidator
from model_service import UserService, OrderService
from model_entities import Product
from view_console import ConsoleView
from controller_user import UserController
from controller_order import OrderController


def build_application():
    """Factory function assembling repositories, services, view and controllers."""
    user_repository = UserRepository()
    product_repository = ProductRepository()
    order_repository = OrderRepository()

    user_validator = UserValidator()
    order_validator = OrderValidator()

    user_service = UserService(user_repository, user_validator)
    order_service = OrderService(
        user_repository, product_repository, order_repository, order_validator
    )

    view = ConsoleView()

    user_controller = UserController(user_service, view)
    order_controller = OrderController(order_service, view)

    return {
        "user_repository": user_repository,
        "product_repository": product_repository,
        "order_repository": order_repository,
        "view": view,
        "user_controller": user_controller,
        "order_controller": order_controller,
    }


class ApplicationRunner:
    """Drives a small end-to-end demonstration of the wired MVC application."""

    def __init__(self, components):
        self._components = components

    def seed_catalog(self):
        product_repository = self._components["product_repository"]
        for name, price, stock in [
            ("Keyboard", 45.0, 10),
            ("Mouse", 20.0, 15),
            ("Monitor", 150.0, 3),
        ]:
            product_id = product_repository.next_id()
            product_repository.add(Product(product_id, name, price, stock))

    def run(self):
        self.seed_catalog()

        view = self._components["view"]
        user_controller = self._components["user_controller"]
        order_controller = self._components["order_controller"]
        product_repository = self._components["product_repository"]

        view.show_message("Registering a new user...")
        user = user_controller.register("Ada Lovelace", "ada@example.com", initial_balance=200.0)

        if user is None:
            return

        products = product_repository.all()
        view.show_message("Placing an order...")
        order_controller.place_order(
            user.id,
            [
                {"product_id": products[0].id, "quantity": 2},
                {"product_id": products[1].id, "quantity": 1},
            ],
        )

        view.show_message("Attempting an order that exceeds available stock...")
        order_controller.place_order(
            user.id,
            [{"product_id": products[2].id, "quantity": 100}],
        )

        view.show_message("Attempting to register a duplicate email...")
        user_controller.register("Grace Hopper", "ada@example.com")


def main():
    """Entry point wiring the application and running the demo scenario."""
    components = build_application()
    runner = ApplicationRunner(components)
    runner.run()


if __name__ == "__main__":
    main()