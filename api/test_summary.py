from decimal import Decimal

from summary import numbers_are_valid

FACTS = {
    "rate": Decimal("33.043"),
    "change": Decimal("-0.053"),
    "ma20": Decimal("33.028"),
    "ma60": Decimal("32.673"),
}


def test_accepts_correct_numbers():
    assert numbers_are_valid("收盤 33.043，下跌 0.053，高於 20 日均線 33.028。", FACTS)


def test_rejects_wrong_number():
    assert not numbers_are_valid("收盤 33.043，下跌 0.530。", FACTS)
