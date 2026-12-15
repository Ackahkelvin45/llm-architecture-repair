from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller translating raw request payloads into use-case calls."""

    def __init__(self, order_service):
        self._order_service = order_service

    def handle_place_order(self, payload):
        try:
            items = [
                OrderItemRequest(i["product_id"], i["quantity"])
                for i in payload["items"]
            ]
            request = PlaceOrderRequest(payload["customer_id"], items)
            response = self._order_service.place_order(request)
            return {"status": 201, "body": self._serialize(response)}
        except DomainError as e:
            return {"status": 400, "body": {"error": str(e)}}
        except KeyError as e:
            return {"status": 422, "body": {"error": f"missing field {e}"}}

    def handle_get_order(self, order_id):
        response = self._order_service.get_order(order_id)
        if response is None:
            return {"status": 404, "body": {"error": "order not found"}}
        return {"status": 200, "body": self._serialize(response)}

    @staticmethod
    def _serialize(response):
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "total": response.total,
            "items": [
                {
                    "product_id": i.product_id,
                    "quantity": i.quantity,
                    "unit_price": i.unit_price,
                    "line_total": i.line_total,
                }
                for i in response.items
            ],
        }