"""Automated tests for Problem 3 (starter_v2.py) and starter_v1 backward compatibility."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

import starter_v1 as v1
import starter_v2 as v2

ROOT_DIR = Path(__file__).resolve().parent.parent
V2_SCRIPT = ROOT_DIR / "starter_v2.py"
SAMPLE_V2 = ROOT_DIR / "sample_v2.json"


def test_sample_v2_file_and_stdin() -> None:
    """Verify exact output on sample_v2.json via file argument and stdin."""
    expected = [
        {
            "id": "S1",
            "automatic_discount": 0,
            "voucher_discount": 0,
            "shipping": 30_000,
            "total": 30_000,
        },
        {
            "id": "S2",
            "automatic_discount": 0,
            "voucher_discount": 0,
            "shipping": 30_000,
            "total": 30_001,
        },
        {
            "id": "S3",
            "automatic_discount": 0,
            "voucher_discount": 0,
            "shipping": 30_000,
            "total": 529_999,
        },
    ]

    sample_data = json.loads(SAMPLE_V2.read_text(encoding="utf-8"))
    assert v2.process_orders(sample_data) == expected

    proc_file = subprocess.run(
        [sys.executable, str(V2_SCRIPT), str(SAMPLE_V2)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert json.loads(proc_file.stdout) == expected

    proc_stdin = subprocess.run(
        [sys.executable, str(V2_SCRIPT)],
        input=SAMPLE_V2.read_text(encoding="utf-8"),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert json.loads(proc_stdin.stdout) == expected


@pytest.mark.parametrize(
    ("subtotal", "shipping"),
    [
        (0, 0),
        (0, 30_000),
        (1, 30_000),
        (499_999, 30_000),
        (500_000, 30_000),
        (500_001, 30_000),
        (500_012, 30_000),
        (500_013, 30_000),
        (750_000, 25_000),
        (1_049_999, 30_000),
        (1_050_000, 30_000),
        (1_124_999, 30_000),
        (1_125_000, 30_000),
        (1_125_001, 30_000),
        (2_500_000, 50_000),
        (1_000_000_000, 1_000_000_000),
    ],
)
def test_v2_matches_v1_when_eligible_equals_subtotal(
    subtotal: int, shipping: int
) -> None:
    """Ensure v2 preserves v1 behavior identically when eligible == subtotal."""
    item_v1 = {"id": "COMPAT", "subtotal": subtotal, "shipping": shipping}
    item_v2 = {
        "id": "COMPAT",
        "subtotal": subtotal,
        "shipping": shipping,
        "eligible": subtotal,
    }
    assert v2.evaluate_order(item_v2) == v1.evaluate_order(item_v1)


@pytest.mark.parametrize(
    "base_item",
    [
        {"id": "", "subtotal": 100, "shipping": 0},
        {"id": "INV1", "subtotal": -1, "shipping": 0},
        {"id": "INV2", "subtotal": 0, "shipping": -1},
        {"id": "INV3", "subtotal": 1_000_000_001, "shipping": 0},
        {"id": "INV4", "subtotal": True, "shipping": 0},
        {"id": "INV5", "subtotal": 500_000.0, "shipping": 0},
        {"id": "INV6", "subtotal": "500000", "shipping": 0},
        {"id": "INV7", "subtotal": None, "shipping": 0},
    ],
)
def test_v2_invalid_matches_v1_when_eligible_equals_subtotal(
    base_item: dict[str, object],
) -> None:
    """Ensure v2 returns the same error payload as v1 on invalid base fields."""
    item_v2 = {**base_item, "eligible": base_item["subtotal"]}
    assert v2.evaluate_order(item_v2) == v1.evaluate_order(base_item)


@pytest.mark.parametrize(
    (
        "subtotal",
        "eligible",
        "shipping",
        "exp_discount",
        "exp_shipping",
        "exp_total",
    ),
    [
        # Free shipping still depends on full subtotal, discount on eligible
        (1_050_000, 500_000, 30_000, 0, 0, 1_050_000),
        (1_200_000, 0, 50_000, 0, 0, 1_200_000),
        # Discount applies to eligible while subtotal is below free shipping threshold
        (1_049_999, 500_001, 30_000, 40_000, 30_000, 1_039_999),
        # Discount cap applies to eligible
        (2_000_000, 1_125_000, 35_000, 90_000, 0, 1_910_000),
        (2_000_000, 1_500_000, 35_000, 90_000, 0, 1_910_000),
        # Partial eligible right below cap
        (2_000_000, 1_124_999, 35_000, 89_999, 0, 1_910_001),
    ],
)
def test_v2_eligible_less_than_subtotal(
    subtotal: int,
    eligible: int,
    shipping: int,
    exp_discount: int,
    exp_shipping: int,
    exp_total: int,
) -> None:
    """Verify eligible drives discount while subtotal drives free shipping and total."""
    result = v2.evaluate_order(
        {
            "id": "E_PARTIAL",
            "subtotal": subtotal,
            "shipping": shipping,
            "eligible": eligible,
        }
    )
    assert result == {
        "id": "E_PARTIAL",
        "automatic_discount": exp_discount,
        "voucher_discount": 0,
        "shipping": exp_shipping,
        "total": exp_total,
    }


@pytest.mark.parametrize(
    ("payload", "expected_id"),
    [
        (None, None),
        ({"subtotal": 100, "shipping": 0, "eligible": 100}, None),
        ({"id": "", "subtotal": 100, "shipping": 0, "eligible": 100}, ""),
        ({"id": "M1", "subtotal": 100, "shipping": 0}, "M1"),
        ({"id": "M2", "subtotal": 100, "shipping": 0, "eligible": -1}, "M2"),
        ({"id": "M3", "subtotal": 100, "shipping": 0, "eligible": 101}, "M3"),
        ({"id": "M4", "subtotal": 100, "shipping": 0, "eligible": True}, "M4"),
        ({"id": "M5", "subtotal": 100, "shipping": 0, "eligible": False}, "M5"),
        ({"id": "M6", "subtotal": 100, "shipping": 0, "eligible": 100.0}, "M6"),
        ({"id": "M7", "subtotal": 100, "shipping": 0, "eligible": "100"}, "M7"),
        ({"id": "M8", "subtotal": 100, "shipping": 0, "eligible": None}, "M8"),
        ({"id": "M9", "subtotal": -10, "shipping": 0, "eligible": 0}, "M9"),
    ],
)
def test_v2_invalid_inputs(payload: object, expected_id: object) -> None:
    """Verify invalid v2 inputs (including invalid eligible) return INVALID_INPUT."""
    result = v2.evaluate_order(payload)
    assert result == {"id": expected_id, "error": "INVALID_INPUT"}
    assert set(result.keys()) == {"id", "error"}


def test_v2_extra_fields_ignored_and_mixed_batch() -> None:
    """Extra fields are ignored and invalid entries do not stop remaining orders."""
    batch = [
        {"id": "BAD_ELIGIBLE", "subtotal": 600_000, "shipping": 30_000, "eligible": 600_001},
        {
            "id": "OK_V2",
            "subtotal": 1_050_000,
            "shipping": 30_000,
            "eligible": 600_000,
            "voucher": "IGNORED",
        },
    ]
    assert v2.process_orders(batch) == [
        {"id": "BAD_ELIGIBLE", "error": "INVALID_INPUT"},
        {
            "id": "OK_V2",
            "automatic_discount": 48_000,
            "voucher_discount": 0,
            "shipping": 0,
            "total": 1_002_000,
        },
    ]
