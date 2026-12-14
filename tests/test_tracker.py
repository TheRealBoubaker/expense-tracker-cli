import csv
import pytest
from expense_tracker.storage import JSONStorage
from expense_tracker.tracker import Tracker


# Fixture: every test that asks for "tracker" gets a fresh one in a temp folder
@pytest.fixture
def tracker(tmp_path):
    return Tracker(JSONStorage(tmp_path / "test.json"))


def test_add_and_total(tracker):
    tracker.add(10, "food")
    tracker.add(15.5, "fun")
    assert tracker.total() == 25.5


def test_data_is_saved(tmp_path):
    path = tmp_path / "test.json"
    Tracker(JSONStorage(path)).add(42, "bills")
    reloaded = Tracker(JSONStorage(path))     # new tracker, same file
    assert reloaded.total() == 42             # the data survived


def test_delete(tracker):
    e = tracker.add(10, "food")
    tracker.delete(e.id)
    assert tracker.expenses == []


def test_delete_unknown_id_raises(tracker):
    with pytest.raises(KeyError):
        tracker.delete("nope")


def test_filter_by_month_and_category(tracker):
    tracker.add(10, "food", date="2026-11-05")
    tracker.add(20, "food", date="2026-12-05")
    tracker.add(30, "fun", date="2026-12-06")
    assert len(tracker.filter(month="2026-12")) == 2
    assert len(tracker.filter(month="2026-12", category="food")) == 1


def test_by_category(tracker):
    tracker.add(10, "food")
    tracker.add(5, "food")
    tracker.add(7, "fun")
    assert tracker.by_category() == {"food": 15, "fun": 7}


def test_budget_exceeded(tracker):
    tracker.set_budget("food", 100)
    tracker.add(120, "food", date="2026-12-01")
    status = tracker.budget_status("2026-12")[0]
    assert status["exceeded"] is True
    assert status["percent"] == 120.0


def test_invalid_budget_raises(tracker):
    with pytest.raises(ValueError):
        tracker.set_budget("food", -50)


def test_export_csv(tracker, tmp_path):
    tracker.add(10, "food", "lunch")
    out = tmp_path / "out.csv"
    assert tracker.export_csv(out) == 1
    with open(out) as f:
        rows = list(csv.DictReader(f))        # read the CSV back
    assert rows[0]["description"] == "lunch"