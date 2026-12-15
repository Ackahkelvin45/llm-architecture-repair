"""Presentation layer CLI adapter for the order placement feature."""

from __future__ import annotations

import sys
from typing import Dict, List, Optional

from application_service import (
    PlaceOrderService,
    OrderInput,
    OrderLineInput,
    OrderResult,
    OrderPlacementError,
)
from domain_entity import CustomerId, Money, Sku


class CliController:
    """Adapter that turns raw CLI arguments into application service calls."""

    def __init__(self, service: PlaceOrderService, out: Optional[List[str]] = None) -> None:
        self._service = service
        self._out: List[str] = out if out is not None else sys.stdout_lines if False else []

    def _emit(self, message: str) -> None:
        self._out.append(message)
        print(message)

    def _parse_lines(self, raw: List[str]) -> List[OrderLineInput]:
        lines: List[OrderLineInput] = []
        for chunk in raw:
            sku_text, qty_text, price_text = chunk.split(":")
            lines.append(
                OrderLineInput(
                    sku=Sku(sku_text),
                    quantity=int(qty_text),
                    unit_price=Money(int(price_text)),
                )
            )
        return lines

    def place_order(self, argv: List[str]) -> int:
        """Parse argv, invoke the service, and render a human readable outcome.

        Returns a process exit code (0 on success, 1 on failure).
        """
        if len(argv) < 3:
            self._emit("usage: place-order <customer_id> <sku:qty:price> ...")
            return 1

        customer_id = CustomerId(argv[1])
        try:
            lines = self._parse_lines(argv[2:])
        except (ValueError, IndexError) as exc:
            self._emit(f"invalid line format: {exc}")
            return 1

        try:
            result: OrderResult = self._service.place(
                OrderInput(customer_id=customer_id, lines=lines)
            )
        except OrderPlacementError as exc:
            self._emit(f"could not place order: {exc}")
            return 1

        self._emit(
            f"order {result.order_id.value} placed for {result.customer_id.value} "
            f"total={result.total.amount}"
        )
        return 0

    @property
    def output(self) -> List[str]:
        """Collected console output, useful for tests and embedding."""
        return list(self._out)