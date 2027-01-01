"""Adapter: presentation layer (simulated HTTP/API controller) plus
composition root wiring that assembles core service with adapters.
"""

from core_service import OrderService
from core_domain import InsufficientStockError, PaymentDeclinedError
from adapters_persistence import InMemoryOrderRepository
from adapters_payment import SimplePaymentGatewayAdapter, InMemoryStockCheckerAdapter


class OrderApiController:
    """Thin presentation adapter translating requests into service calls."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, request: dict) -> dict:
        """Handle an inbound place-order request and return a response dict."""
        try:
            order = self._order_service.place_order(
                order_id=request["order_id"],
                customer_id=request["customer_id"],
                raw_items=request["items"],
                card_token=request["card_token"],
            )
            return {
                "status": 201,
                "body": {
                    "order_id": order.order_id,
                    "status": order.status,
                    "total": order.total,
                },
            }
        except InsufficientStockError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except PaymentDeclinedError as exc:
            return {"status": 402, "body": {"error": str(exc)}}

    def handle_get_order(self, order_id: str) -> dict:
        """Handle an inbound get-order request."""
        order = self._order_service.get_order(order_id)
        if order is None:
            return {"status": 404, "body": {"error": "order not found"}}
        return {
            "status": 200,
            "body": {
                "order_id": order.order_id,
                "status": order.status,
                "total": order.total,
            },
        }


def build_order_api_controller() -> OrderApiController:
    """Composition root: wire core service with concrete adapters."""
    repository = InMemoryOrderRepository()
    payment_gateway = SimplePaymentGatewayAdapter()
    stock_checker = InMemoryStockCheckerAdapter()
    stock_checker.set_stock("SKU-1", 10)
    stock_checker.set_stock("SKU-2", 5)

    service = OrderService(
        repository=repository,
        payment_gateway=payment_gateway,
        stock_checker=stock_checker,
    )
    return OrderApiController(service)


if __name__ == "__main__":
    controller = build_order_api_controller()

    response = controller.handle_place_order(
        {
            "order_id": "ORD-1",
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "SKU-1", "unit_price": 9.99, "quantity": 2},
                {"product_id": "SKU-2", "unit_price": 19.99, "quantity": 1},
            ],
            "card_token": "VALID_TOKEN",
        }
    )
    print("Place order:", response)

    fetched = controller.handle_get_order("ORD-1")
    print("Get order:", fetched)

    failed = controller.handle_place_order(
        {
            "order_id": "ORD-2",
            "customer_id": "CUST-2",
            "items": [{"product_id": "SKU-2", "unit_price": 19.99, "quantity": 2}],
            "card_token": "DECLINE_ME",
        }
    )
    print("Declined order:", failed)