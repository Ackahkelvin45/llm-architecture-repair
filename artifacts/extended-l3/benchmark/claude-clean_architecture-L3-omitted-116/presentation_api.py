from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation layer controller exposing order operations to external clients."""

    def __init__(self, order_service):
        self._order_service = order_service

    def place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(i["product_id"], i["quantity"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(customer_id=payload["customer_id"], items=items)
            response = self._order_service.place_order(request)
            return {"status": "success", "data": self._serialize(response)}
        except DomainError as e:
            return {"status": "error", "message": str(e)}

    def get_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.get_order(order_id)
            return {"status": "success", "data": self._serialize(response)}
        except DomainError as e:
            return {"status": "error", "message": str(e)}

    def _serialize(self, response):
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "total": response.total,
            "items": [vars(i) for i in response.items],
        }