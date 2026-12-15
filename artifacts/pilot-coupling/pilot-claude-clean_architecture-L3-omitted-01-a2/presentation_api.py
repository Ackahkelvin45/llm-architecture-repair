from application_service import OrderService
from application_dto import PlaceOrderRequestDTO, OrderItemRequestDTO
from domain_exceptions import DomainException


class OrderApiController:
    """Presentation-layer controller translating raw request payloads into use case calls."""

    def __init__(self, service: OrderService):
        self._service = service

    def handle_place_order(self, payload: dict) -> dict:
        """Handles a request to place a new order and returns a JSON-serializable dict."""
        try:
            items = [
                OrderItemRequestDTO(**item_payload)
                for item_payload in payload.get("items", [])
            ]
            request = PlaceOrderRequestDTO(customer_id=payload["customer_id"], items=items)
            response = self._service.place_order(request)
            return {"status": "success", "data": self._serialize(response)}
        except DomainException as error:
            return {"status": "error", "message": str(error)}
        except (KeyError, TypeError, ValueError) as error:
            return {"status": "error", "message": f"Invalid request: {error}"}

    def handle_get_order(self, order_id: str) -> dict:
        """Handles a request to fetch a single order by identifier."""
        try:
            response = self._service.get_order(order_id)
            return {"status": "success", "data": self._serialize(response)}
        except DomainException as error:
            return {"status": "error", "message": str(error)}

    def handle_cancel_order(self, order_id: str) -> dict:
        """Handles a request to cancel an existing order."""
        try:
            response = self._service.cancel_order(order_id)
            return {"status": "success", "data": self._serialize(response)}
        except DomainException as error:
            return {"status": "error", "message": str(error)}

    def handle_list_orders(self) -> dict:
        """Handles a request to list all orders."""
        responses = self._service.list_orders()
        return {"status": "success", "data": [self._serialize(r) for r in responses]}

    def _serialize(self, response) -> dict:
        """Converts an OrderResponseDTO into a plain dictionary."""
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "total_amount": response.total_amount,
            "items": [item.__dict__ for item in response.items],
        }