import json

from model_repository import UserRepository, ProductRepository, OrderRepository
from model_user_service import UserService
from model_order_service import OrderService
from controller_user_controller import UserController
from controller_order_controller import OrderController


class Application:
    """Composition root wiring repositories, services, views and controllers together."""

    def __init__(self):
        self.user_repository = UserRepository()
        self.product_repository = ProductRepository()
        self.order_repository = OrderRepository()

        self.user_service = UserService(self.user_repository)
        self.order_service = OrderService(
            self.product_repository, self.order_repository, self.user_repository
        )

        self.user_controller = UserController(self.user_service)
        self.order_controller = OrderController(self.order_service)

        self._seed_products()

    def _seed_products(self):
        self.product_repository.add("Widget", 9.99, 100)
        self.product_repository.add("Gadget", 19.99, 50)
        self.product_repository.add("Gizmo", 29.99, 10)


def create_app():
    """Factory function returning a fully wired Application instance."""
    return Application()


def main():
    app = create_app()

    reg_response = app.user_controller.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "supersecret",
    })
    print("Register:", json.dumps(reg_response, indent=2))

    user_id = reg_response["data"]["user_id"] if reg_response["success"] else None

    if user_id is not None:
        order_response = app.order_controller.handle_place_order({
            "user_id": user_id,
            "items": [
                {"product_id": 1, "quantity": 2},
                {"product_id": 3, "quantity": 1},
            ],
        })
        print("Order:", json.dumps(order_response, indent=2))

        bad_order_response = app.order_controller.handle_place_order({
            "user_id": user_id,
            "items": [{"product_id": 3, "quantity": 999}],
        })
        print("Bad Order:", json.dumps(bad_order_response, indent=2))


if __name__ == "__main__":
    main()