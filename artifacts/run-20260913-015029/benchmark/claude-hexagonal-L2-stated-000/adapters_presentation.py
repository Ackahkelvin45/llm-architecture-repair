"""adapters_presentation.py"""
from ports_api import PlaceOrderInputPort, OrderPresenterPort
from core_service import OrderService
from core_domain import OrderNotFoundError


class ConsoleOrderPresenter(OrderPresenterPort):
    """
    Adapter that renders order results as simple dictionaries suitable
    for console output or serialization to JSON.
    """

    def present_order(self, order_data):
        return {"status": "ok", "order": order_data}

    def present_error(self, message):
        return {"status": "error", "message": message}


class OrderController(PlaceOrderInputPort):
    """
    Driving adapter exposing order placement to external callers
    (e.g. an HTTP layer that is not implemented here).

    properties: controller
    """

    def __init__(self, service: OrderService, presenter: OrderPresenterPort):
        self._service = service
        self._presenter = presenter

    def place_order(self, customer_id, items_data):
        try:
            order = self._service.place_order(customer_id, items_data)
            data = {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "total": order.total(),
            }
            return self._presenter.present_order(data)
        except ValueError as exc:
            return self._presenter.present_error(str(exc))

    def get_order(self, order_id):
        try:
            order = self._service.get_order(order_id)
            data = {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "total": order.total(),
            }
            return self._presenter.present_order(data)
        except OrderNotFoundError as exc:
            return self._presenter.present_error(str(exc))


if __name__ == "__main__":
    from adapters_repository import InMemoryOrderRepository

    repo = InMemoryOrderRepository()
    service = OrderService(repo)
    presenter = ConsoleOrderPresenter()
    controller = OrderController(service, presenter)

    result = controller.place_order(
        "cust-1", [{"product_id": "p1", "quantity": 2, "unit_price": 9.99}]
    )
    print(result)