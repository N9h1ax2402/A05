"""Order checkout calculator v2 with eligible amount support (Problem 3)."""

from __future__ import annotations

import json
import sys
from typing import Any

MIN_AMOUNT = 0
MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 500_000
DISCOUNT_RATE_NUMERATOR = 8
DISCOUNT_RATE_DENOMINATOR = 100
DISCOUNT_CAP = 90_000
FREE_SHIPPING_THRESHOLD = 1_050_000
ERROR_INVALID_INPUT = "INVALID_INPUT"


def _is_valid_int(
    value: Any, min_val: int = MIN_AMOUNT, max_val: int = MAX_AMOUNT
) -> bool:
    """Return True only for strict integers within [min_val, max_val]."""
    return type(value) is int and min_val <= value <= max_val


def evaluate_order(item: Any) -> dict[str, Any]:
    """Validate and calculate checkout totals for a single v2 order object."""
    if not isinstance(item, dict):
        return {"id": None, "error": ERROR_INVALID_INPUT}

    order_id = item.get("id")
    if not isinstance(order_id, str) or order_id.strip() == "":
        return {"id": order_id, "error": ERROR_INVALID_INPUT}

    if "subtotal" not in item or "shipping" not in item or "eligible" not in item:
        return {"id": order_id, "error": ERROR_INVALID_INPUT}

    subtotal = item["subtotal"]
    shipping = item["shipping"]
    eligible = item["eligible"]
    if not (_is_valid_int(subtotal) and _is_valid_int(shipping)):
        return {"id": order_id, "error": ERROR_INVALID_INPUT}

    if not _is_valid_int(eligible, MIN_AMOUNT, subtotal):
        return {"id": order_id, "error": ERROR_INVALID_INPUT}

    if eligible > DISCOUNT_THRESHOLD:
        automatic_discount = min(
            (eligible * DISCOUNT_RATE_NUMERATOR) // DISCOUNT_RATE_DENOMINATOR,
            DISCOUNT_CAP,
        )
    else:
        automatic_discount = 0

    voucher_discount = 0
    effective_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping
    total = subtotal - automatic_discount - voucher_discount + effective_shipping

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": effective_shipping,
        "total": total,
    }


def process_orders(orders: list[Any]) -> list[dict[str, Any]]:
    """Evaluate every item in the order list without aborting on invalid entries."""
    return [evaluate_order(item) for item in orders]


def main(argv: list[str] | None = None) -> int:
    """Read a JSON array from file path arg or stdin and print JSON results."""
    args = sys.argv[1:] if argv is None else argv
    try:
        if len(args) >= 1:
            with open(args[0], "r", encoding="utf-8") as infile:
                payload = json.load(infile)
        else:
            payload = json.load(sys.stdin)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Failed to read valid JSON input: {exc}", file=sys.stderr)
        return 1

    if not isinstance(payload, list):
        print("Input JSON root must be an array.", file=sys.stderr)
        return 1

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(process_orders(payload), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
