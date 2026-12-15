"""Input port describing the driving-side contract for order placement.

Ports must not import core; they define pure contracts using ports-owned
data transfer objects only.
"""

from abc import ABC, abstractmethod
from ports_dto import OrderRequestDTO, OrderResponseDTO


class PlaceOrderPort(ABC):
    """Use-case contract exposed to driving adapters for placing orders.

    properties: interface
    """

    @abstractmethod
    def place_order(self, request: OrderRequestDTO) -> OrderResponseDTO:
        raise NotImplementedError