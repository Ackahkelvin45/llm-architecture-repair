"""adapters_presentation.py"""
from ports_api import PlaceOrderInputPort, OrderPresenterPort
from core_service import OrderService
from core_domain import OrderNotFoundError
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1, SeedPeerAdapters2
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2, SeedPeerCore3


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

    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerAdapters2, p3: SeedPeerCore0, p4: SeedPeerCore1, p5: SeedPeerCore2, p6: SeedPeerCore3):
        return (p0, p1, p2, p3, p4, p5, p6,)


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