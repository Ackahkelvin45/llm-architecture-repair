"""Presentation layer: a thin, framework-free command-line API surface."""

from __future__ import annotations

from typing import List, Sequence

from application_service import OrderService, PlaceOrderItem


class OrderApi:
    """Entry point translating raw string input into application calls."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, raw_tokens: Sequence[str]) -> str:
        """Parse `order_id customer_id product:price:qty ...` and place it.

        Returns a human-readable summary string.
        """
        if len(raw_tokens) < 3:
            return "ERROR: usage: place <order_id> <customer_id> <product:price:qty> ..."

        order_id = raw_tokens[0]
        customer_id = raw_tokens[1]
        items: List[PlaceOrderItem] = []

        for token in raw_tokens[2:]:
            parts = token.split(":")
            if len(parts) != 3:
                return f"ERROR: bad item token {token!r}"
            product_id, price, qty = parts
            try:
                items.append(
                    PlaceOrderItem(
                        product_id=product_id,
                        unit_price_cents=int(price),
                        quantity=int(qty),
                    )
                )
            except ValueError:
                return f"ERROR: non-numeric price or quantity in {token!r}"

        try:
            result = self._service.place_order(order_id, customer_id, items)
        except Exception as exc:  # presentation boundary converts errors to text
            return f"ERROR: {exc}"

        return (
            f"OK order={result.order_id} payment={result.payment_reference} "
            f"total={result.total_cents} {result.currency}"
        )

    def show_order(self, order_id: str) -> str:
        """Return a textual summary of an existing order."""
        try:
            status, total_cents, currency = self._service.summarize(order_id)
        except Exception as exc:
            return f"ERROR: {exc}"
        return f"order={order_id} status={status} total={total_cents} {currency}"