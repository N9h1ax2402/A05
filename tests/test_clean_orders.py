"""Automated tests for Problem 1 (clean_orders.py)."""

import csv
import json
from pathlib import Path

import clean_orders

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_real_orders_csv_outputs(tmp_path: Path) -> None:
    """Verify full cleaning pipeline against the provided orders.csv dataset."""
    clean_path = tmp_path / "clean.csv"
    excluded_path = tmp_path / "excluded.csv"
    summary_path = tmp_path / "summary.json"

    clean_rows, excluded_rows, summary = clean_orders.clean_orders_file(
        input_path=ROOT_DIR / "orders.csv",
        clean_path=clean_path,
        excluded_path=excluded_path,
        summary_path=summary_path,
    )

    assert len(clean_rows) == 20
    assert len(excluded_rows) == 30
    assert summary["valid_orders"] == 20
    assert summary["revenue_vnd"] == 9_582_500
    assert summary["revenue_by_customer"] == {
        "C01": 1_070_000,
        "C02": 2_290_000,
        "C03": 1_620_000,
        "C04": 1_130_000,
        "C05": 710_000,
        "C06": 970_000,
        "C07": 1_792_500,
    }

    top_customer = max(
        summary["revenue_by_customer"].items(), key=lambda pair: pair[1]
    )
    assert top_customer == ("C02", 2_290_000)

    with clean_path.open("r", newline="", encoding="utf-8") as f:
        clean_csv_rows = list(csv.DictReader(f))
    assert len(clean_csv_rows) == 20
    clean_by_id = {row["order_id"]: row for row in clean_csv_rows}
    assert clean_by_id["O030"]["revenue_vnd"] == "0"
    assert clean_by_id["O006"]["revenue_vnd"] == "612500"
    assert sum(int(row["revenue_vnd"]) for row in clean_csv_rows) == 9_582_500

    with excluded_path.open("r", newline="", encoding="utf-8") as f:
        excluded_csv_rows = list(csv.DictReader(f))
    assert len(excluded_csv_rows) == 30
    excluded_by_row = {int(row["row"]): row for row in excluded_csv_rows}
    assert excluded_by_row[12] == {
        "row": "12",
        "order_id": "O012",
        "reason": "MISSING_AMOUNT",
    }
    assert excluded_by_row[21] == {
        "row": "21",
        "order_id": "O018",
        "reason": "NEGATIVE_AMOUNT",
    }
    assert excluded_by_row[23] == {
        "row": "23",
        "order_id": "O024",
        "reason": "CURRENCY",
    }
    assert excluded_by_row[30] == {
        "row": "30",
        "order_id": "O012",
        "reason": "DUPLICATE",
    }
    assert excluded_by_row[33] == {
        "row": "33",
        "order_id": "O030",
        "reason": "DUPLICATE",
    }
    assert excluded_by_row[50] == {
        "row": "50",
        "order_id": "O006",
        "reason": "DUPLICATE",
    }

    loaded_summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert loaded_summary == summary


def test_exclusion_reason_priority_order() -> None:
    """Ensure exclusion priority follows DUPLICATE > STATUS > MISSING > NEGATIVE > CURRENCY."""
    rows = [
        # Row 2: STATUS beats MISSING_AMOUNT, NEGATIVE_AMOUNT, and CURRENCY
        {
            "order_id": "A1",
            "customer_id": "C1",
            "status": "CANCELLED",
            "amount": "",
            "currency": "EUR",
        },
        # Row 3: DUPLICATE beats STATUS even when first occurrence was excluded
        {
            "order_id": "A1",
            "customer_id": "C1",
            "status": "PENDING",
            "amount": "-50",
            "currency": "EUR",
        },
        # Row 4: MISSING_AMOUNT beats CURRENCY
        {
            "order_id": "A2",
            "customer_id": "C1",
            "status": "COMPLETED",
            "amount": "",
            "currency": "EUR",
        },
        # Row 5: NEGATIVE_AMOUNT beats CURRENCY
        {
            "order_id": "A3",
            "customer_id": "C1",
            "status": "COMPLETED",
            "amount": "-10",
            "currency": "EUR",
        },
        # Row 6: CURRENCY when other checks pass
        {
            "order_id": "A4",
            "customer_id": "C1",
            "status": "COMPLETED",
            "amount": "100",
            "currency": "JPY",
        },
    ]

    clean_rows, excluded_rows, summary = clean_orders.process_orders(rows)
    assert clean_rows == []
    assert excluded_rows == [
        {"row": 2, "order_id": "A1", "reason": "STATUS"},
        {"row": 3, "order_id": "A1", "reason": "DUPLICATE"},
        {"row": 4, "order_id": "A2", "reason": "MISSING_AMOUNT"},
        {"row": 5, "order_id": "A3", "reason": "NEGATIVE_AMOUNT"},
        {"row": 6, "order_id": "A4", "reason": "CURRENCY"},
    ]
    assert summary == {
        "valid_orders": 0,
        "revenue_vnd": 0,
        "revenue_by_customer": {},
    }


def test_zero_amount_valid_and_excluded_customer_omitted() -> None:
    """Zero amount COMPLETED orders are retained; customers without valid orders are omitted."""
    rows = [
        {
            "order_id": "Z1",
            "customer_id": "C_VALID",
            "status": "COMPLETED",
            "amount": "0",
            "currency": "VND",
        },
        {
            "order_id": "Z2",
            "customer_id": "C_VALID",
            "status": "COMPLETED",
            "amount": "2",
            "currency": "USD",
        },
        {
            "order_id": "Z3",
            "customer_id": "C_ONLY_BAD",
            "status": "REFUNDED",
            "amount": "100000",
            "currency": "VND",
        },
    ]

    clean_rows, excluded_rows, summary = clean_orders.process_orders(rows)
    assert clean_rows == [
        {"order_id": "Z1", "customer_id": "C_VALID", "revenue_vnd": 0},
        {"order_id": "Z2", "customer_id": "C_VALID", "revenue_vnd": 49_000},
    ]
    assert excluded_rows == [{"row": 4, "order_id": "Z3", "reason": "STATUS"}]
    assert summary == {
        "valid_orders": 2,
        "revenue_vnd": 49_000,
        "revenue_by_customer": {"C_VALID": 49_000},
    }
