"""Clean and summarize order records from orders.csv for Problem 1."""

from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

USD_TO_VND_RATE = 24_500
SUPPORTED_CURRENCIES = frozenset({"VND", "USD"})
VALID_STATUS = "COMPLETED"
INT_PATTERN = re.compile(r"-?\d+")


def _parse_strict_int(raw_value: str, row_num: int, order_id: str) -> int:
    """Parse a strict integer string without underscores or decimal points."""
    stripped = raw_value.strip()
    if not INT_PATTERN.fullmatch(stripped):
        raise ValueError(
            f"Invalid non-integer amount {raw_value!r} at row {row_num} (order_id={order_id})"
        )
    return int(stripped)


def process_orders(
    rows: list[dict[str, str]],
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    """Filter valid orders, record exclusions by priority, and build summary."""
    seen_order_ids: set[str] = set()
    clean_rows: list[dict[str, object]] = []
    excluded_rows: list[dict[str, object]] = []
    revenue_by_customer: dict[str, int] = defaultdict(int)

    for row_num, row in enumerate(rows, start=2):
        order_id = (row.get("order_id") or "").strip()
        customer_id = (row.get("customer_id") or "").strip()
        status = (row.get("status") or "").strip()
        amount_str = row.get("amount") or ""
        currency = (row.get("currency") or "").strip()

        if order_id in seen_order_ids:
            excluded_rows.append(
                {"row": row_num, "order_id": order_id, "reason": "DUPLICATE"}
            )
            continue
        seen_order_ids.add(order_id)

        if status != VALID_STATUS:
            excluded_rows.append(
                {"row": row_num, "order_id": order_id, "reason": "STATUS"}
            )
            continue

        if amount_str.strip() == "":
            excluded_rows.append(
                {"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"}
            )
            continue

        amount = _parse_strict_int(amount_str, row_num, order_id)
        if amount < 0:
            excluded_rows.append(
                {"row": row_num, "order_id": order_id, "reason": "NEGATIVE_AMOUNT"}
            )
            continue

        if currency not in SUPPORTED_CURRENCIES:
            excluded_rows.append(
                {"row": row_num, "order_id": order_id, "reason": "CURRENCY"}
            )
            continue

        revenue_vnd = amount * USD_TO_VND_RATE if currency == "USD" else amount
        clean_rows.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "revenue_vnd": revenue_vnd,
            }
        )
        revenue_by_customer[customer_id] += revenue_vnd

    sorted_by_customer = dict(sorted(revenue_by_customer.items()))
    total_revenue = sum(sorted_by_customer.values())
    summary: dict[str, object] = {
        "valid_orders": len(clean_rows),
        "revenue_vnd": total_revenue,
        "revenue_by_customer": sorted_by_customer,
    }
    return clean_rows, excluded_rows, summary


def clean_orders_file(
    input_path: Path,
    clean_path: Path,
    excluded_path: Path,
    summary_path: Path,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, object]]:
    """Read input CSV, process orders, and write clean.csv, excluded.csv, summary.json."""
    with input_path.open("r", newline="", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        rows = list(reader)

    clean_rows, excluded_rows, summary = process_orders(rows)

    with clean_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["order_id", "customer_id", "revenue_vnd"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(clean_rows)

    with excluded_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["row", "order_id", "reason"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(excluded_rows)

    with summary_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")

    return clean_rows, excluded_rows, summary


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for cleaning orders CSV."""
    args = sys.argv[1:] if argv is None else argv
    input_path = Path(args[0]) if len(args) >= 1 else Path("orders.csv")
    output_dir = Path(args[1]) if len(args) >= 2 else Path(".")
    output_dir.mkdir(parents=True, exist_ok=True)

    _, excluded_rows, summary = clean_orders_file(
        input_path=input_path,
        clean_path=output_dir / "clean.csv",
        excluded_path=output_dir / "excluded.csv",
        summary_path=output_dir / "summary.json",
    )
    print(
        f"Processed {input_path}: valid_orders={summary['valid_orders']}, "
        f"excluded_orders={len(excluded_rows)}, revenue_vnd={summary['revenue_vnd']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
