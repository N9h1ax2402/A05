"""Automated tests for Problem 2 (starter_v1.py)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

import starter_v1 as v1

ROOT_DIR = Path(__file__).resolve().parent.parent
V1_SCRIPT = ROOT_DIR / "starter_v1.py"
SAMPLE_V1 = ROOT_DIR / "sample_v1.json"


def test_sample_v1_file_and_stdin() -> None:
    """Verify exact output on sample_v1.json via file argument and stdin."""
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

    sample_data = json.loads(SAMPLE_V1.read_text(encoding="utf-8"))
    assert v1.process_orders(sample_data) == expected

    proc_file = subprocess.run(
        [sys.executable, str(V1_SCRIPT), str(SAMPLE_V1)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert json.loads(proc_file.stdout) == expected

    proc_stdin = subprocess.run(
        [sys.executable, str(V1_SCRIPT)],
        input=SAMPLE_V1.read_text(encoding="utf-8"),
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert json.loads(proc_stdin.stdout) == expected


@pytest.mark.parametrize(
    ("subtotal", "shipping", "exp_discount", "exp_shipping", "exp_total"),
    [
        (0, 0, 0, 0, 0),
        (0, 30_000, 0, 30_000, 30_000),
        (1, 30_000, 0, 30_000, 30_001),
        (499_999, 30_000, 0, 30_000, 529_999),
        (500_000, 30_000, 0, 30_000, 530_000),
        (500_001, 30_000, 40_000, 30_000, 490_001),
        (500_012, 30_000, 40_000, 30_000, 490_012),
        (500_013, 30_000, 40_001, 30_000, 490_012),
        (1_049_999, 30_000, 83_999, 30_000, 996_000),
        (1_050_000, 30_000, 84_000, 0, 966_000),
        (1_124_999, 30_000, 89_999, 0, 1_035_000),
        (1_125_000, 30_000, 90_000, 0, 1_035_000),
        (1_125_001, 30_000, 90_000, 0, 1_035_001),
        (1_000_000_000, 1_000_000_000, 90_000, 0, 999_910_000),
        (100_000, 1_000_000_000, 0, 1_000_000_000, 1_000_100_000),
    ],
)
def test_v1_boundary_calculations(
    subtotal: int,
    shipping: int,
    exp_discount: int,
    exp_shipping: int,
    exp_total: int,
) -> None:
    """Verify threshold, floor rounding, cap, free shipping, and upper bounds."""
    result = v1.evaluate_order(
        {"id": "B1", "subtotal": subtotal, "shipping": shipping}
    )
    assert result == {
        "id": "B1",
        "automatic_discount": exp_discount,
        "voucher_discount": 0,
        "shipping": exp_shipping,
        "total": exp_total,
    }


@pytest.mark.parametrize(
    ("payload", "expected_id"),
    [
        (None, None),
        (123, None),
        ([], None),
        ({"subtotal": 100, "shipping": 0}, None),
        ({"id": 123, "subtotal": 100, "shipping": 0}, 123),
        ({"id": None, "subtotal": 100, "shipping": 0}, None),
        ({"id": "", "subtotal": 100, "shipping": 0}, ""),
        ({"id": "   ", "subtotal": 100, "shipping": 0}, "   "),
        ({"id": "E1", "shipping": 0}, "E1"),
        ({"id": "E2", "subtotal": 100}, "E2"),
        ({"id": "E3", "subtotal": -1, "shipping": 0}, "E3"),
        ({"id": "E4", "subtotal": 0, "shipping": -1}, "E4"),
        ({"id": "E5", "subtotal": 1_000_000_001, "shipping": 0}, "E5"),
        ({"id": "E6", "subtotal": 0, "shipping": 1_000_000_001}, "E6"),
        ({"id": "E7", "subtotal": True, "shipping": 0}, "E7"),
        ({"id": "E8", "subtotal": False, "shipping": 0}, "E8"),
        ({"id": "E9", "subtotal": 0, "shipping": True}, "E9"),
        ({"id": "E10", "subtotal": 500000.0, "shipping": 0}, "E10"),
        ({"id": "E11", "subtotal": 0, "shipping": 10.5}, "E11"),
        ({"id": "E12", "subtotal": "500000", "shipping": 0}, "E12"),
        ({"id": "E13", "subtotal": None, "shipping": 0}, "E13"),
        ({"id": "E14", "subtotal": 0, "shipping": None}, "E14"),
    ],
)
def test_v1_invalid_inputs(payload: object, expected_id: object) -> None:
    """Verify invalid items return only id and error=INVALID_INPUT."""
    result = v1.evaluate_order(payload)
    assert result == {"id": expected_id, "error": "INVALID_INPUT"}
    assert set(result.keys()) == {"id", "error"}


def test_v1_extra_fields_ignored_and_mixed_batch() -> None:
    """Extra fields are ignored and invalid items do not stop subsequent items."""
    batch = [
        {"id": "BAD1", "subtotal": True, "shipping": 10_000},
        {
            "id": "OK1",
            "subtotal": 1_050_000,
            "shipping": 25_000,
            "voucher": "PROMO50",
            "eligible": 0,
            "extra": {"note": "ignored"},
        },
        "not-an-object",
        {"id": "OK2", "subtotal": 600_000, "shipping": 15_000},
    ]

    results = v1.process_orders(batch)
    assert results == [
        {"id": "BAD1", "error": "INVALID_INPUT"},
        {
            "id": "OK1",
            "automatic_discount": 84_000,
            "voucher_discount": 0,
            "shipping": 0,
            "total": 966_000,
        },
        {"id": None, "error": "INVALID_INPUT"},
        {
            "id": "OK2",
            "automatic_discount": 48_000,
            "voucher_discount": 0,
            "shipping": 15_000,
            "total": 567_000,
        },
    ]
