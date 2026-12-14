import pytest
from expense_tracker.models import Expense, Category


def test_create_expense():
    e = Expense(12.5, "food", "lunch")
    assert e.amount == 12.5
    assert e.category == Category.FOOD        # "food" was converted to the Enum
    assert len(e.id) == 8                     # auto-generated ID


def test_negative_amount_raises():
    with pytest.raises(ValueError):           # we EXPECT an error
        Expense(-5, "food")


def test_invalid_category_raises():
    with pytest.raises(ValueError):
        Expense(10, "pizza")                  # "pizza" is not in Category


def test_to_dict_and_back():
    e = Expense(20, "fun", "cinema", date="2026-12-01")
    copy = Expense.from_dict(e.to_dict())     # save -> load round trip
    assert copy == e                          # dataclasses compare field by field