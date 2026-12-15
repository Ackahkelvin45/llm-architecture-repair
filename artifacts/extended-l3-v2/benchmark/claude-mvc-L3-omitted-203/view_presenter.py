"""Presenter classes translating domain entities into plain dictionaries."""


class UserPresenter:
    """Formats User entities into a display-friendly structure."""

    @staticmethod
    def to_dict(user):
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "balance": round(user.balance, 2),
        }


class OrderPresenter:
    """Formats Order entities into a display-friendly structure."""

    @staticmethod
    def to_dict(order):
        return {
            "id": order.id,
            "user_id": order.user_id,
            "status": order.status,
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                    "subtotal": round(item.subtotal(), 2),
                }
                for item in order.items
            ],
            "total": round(order.total(), 2),
        }