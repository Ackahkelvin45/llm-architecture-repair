from domain_entity import Customer
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_payment import FakePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Wires concrete infrastructure implementations to application services and presentation
    controllers, forming the single place where cross-layer dependencies are assembled."""

    @staticmethod
    def build_order_controller() -> OrderController:
        order_repository = InMemoryOrderRepository()
        customer_repository = InMemoryCustomerRepository()
        payment_gateway = FakePaymentGateway()
        notification_service = ConsoleNotificationService()

        customer_repository.save(
            Customer(customer_id="cust-1", name="Ada Lovelace", email="ada@example.com")
        )

        order_service = OrderService(
            order_repository=order_repository,
            customer_repository=customer_repository,
            payment_gateway=payment_gateway,
            notification_service=notification_service,
        )
        return OrderController(order_service)


def main() -> None:
    controller = CompositionRoot.build_order_controller()

    place_result = controller.handle_place_order(
        {
            "customer_id": "cust-1",
            "items": [
                {"product_id": "sku-42", "quantity": 2, "unit_price": "19.99", "currency": "USD"},
                {"product_id": "sku-7", "quantity": 1, "unit_price": "5.00", "currency": "USD"},
            ],
        }
    )
    print("Place order:", place_result)

    order_id = place_result["body"]["order_id"]

    pay_result = controller.handle_pay_order(order_id)
    print("Pay order:", pay_result)

    status_result = controller.handle_get_order_status(order_id)
    print("Order status:", status_result)


if __name__ == "__main__":
    main()