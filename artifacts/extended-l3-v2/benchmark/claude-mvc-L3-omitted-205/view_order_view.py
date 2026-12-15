from view_response import BaseView, ViewResponse


class OrderView(BaseView):
    """Formats Order domain objects into response envelopes for callers."""

    def render_order_success(self, order):
        data = {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "status": order.status.value,
            "total": order.total,
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in order.items
            ],
        }
        return ViewResponse(True, data=data).to_dict()