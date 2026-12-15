from abc import ABC, abstractmethod


class OrderRepositoryInterface(ABC):
    """Core-defined output port describing order persistence behaviour.

    Stateful persistence adapters depend on this core-defined interface
    directly instead of on the ports layer, keeping the stateful adapter
    decoupled from the ports package as required by the architecture.
    """

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id):
        raise NotImplementedError

    @abstractmethod
    def list_all(self):
        raise NotImplementedError