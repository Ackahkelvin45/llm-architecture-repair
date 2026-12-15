from domain_entities import Order


class OrderRepositoryInterface:
    """Abstract persistence port that use cases depend upon.

    Concrete adapters live in the infrastructure layer and implement this
    contract without the domain having any knowledge of storage details.
    """

    def save(self, order: Order) -> None:
        raise NotImplementedError

    def get_by_id(self, order_id):
        raise NotImplementedError