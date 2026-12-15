from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderApiController:
    """Presentation-layer controller adapting raw request dictionaries to the application service."""

    def __init__(self, order_service):
        self._service = order_service

    def handle_place_order(self, payload):
        try:
            items = [
                OrderItemRequest(
                    i["product_id"], i["quantity"], i["unit_price"], i.get("currency", "USD")
                )
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                payload["customer_id"],
                payload["customer_name"],
                payload["customer_email"],
                items,
            )
            response = self._service.place_order(request)
            return {
                "status_code": 201,
                "body": {
                    "order_id": response.order_id,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "currency": response.currency,
                },
            }
        except DomainError as e:
            return {"status_code": 400, "body": {"error": str(e)}}
        except KeyError as e:
            return {"status_code": 422, "body": {"error": f"Missing field: {e}"}}

    def handle_get_order(self, order_id):
        try:
            order = self._service.get_order(order_id)
            return {
                "status_code": 200,
                "body": {
                    "order_id": order.order_id,
                    "status": order.status,
                    "customer": order.customer.name,
                },
            }
        except DomainError as e:
            return {"status_code": 404, "body": {"error": str(e)}}

    def handle_cancel_order(self, order_id):
        try:
            order = self._service.cancel_order(order_id)
            return {
                "status_code": 200,
                "body": {"order_id": order.order_id, "status": order.status},
            }
        except DomainError as e:
            return {"status_code": 400, "body": {"error": str(e)}}