class OrderResultSerializer:
    """Serializes application-layer results into plain dictionaries for transport."""

    def to_dict(self, result):
        return {
            "order_id": result.order_id,
            "status": result.status,
            "total_amount": result.total_amount,
            "currency": result.currency,
        }