from datetime import date
from decimal import Decimal

import pytest

from main import clean


def test_clean_converts_types():
    records = [{"日期": "20261222", "NTD_USD": "33.12"}]
    assert clean(records) == [(date(2026, 12, 22), Decimal("33.12"))]


def test_clean_rejects_invalid_date():
    records = [{"日期": "20260230", "NTD_USD": "33.12"}]
    with pytest.raises(ValueError):
        clean(records)
