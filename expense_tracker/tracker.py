from collections import defaultdict          # dict with a default value
from expense_tracker.models import Expense, Category
from expense_tracker.storage import JSONStorage
import csv

class Tracker:
    """Main logic: manage expenses and budgets."""

    def __init__(self, storage: JSONStorage | None = None):
        # "JSONStorage | None" = either a JSONStorage or nothing
        self.storage = storage or JSONStorage()      # use the given one, or a default
        self.expenses = self.storage.load_expenses()
        self.budgets = self.storage.load_budgets()

    def _save(self) -> None:
        # The _ at the start = "internal method, not meant to be used from outside"
        self.storage.save_all(self.expenses, self.budgets)

    # ---------- Expenses ----------
    def add(self, amount: float, category: str, description: str = "",
            date: str | None = None) -> Expense:
        """Create an expense, store it, and return it."""
        kwargs = {"date": date} if date else {}      # only pass date if given
        expense = Expense(amount, category, description, **kwargs)
        self.expenses.append(expense)
        self._save()
        return expense

    def delete(self, expense_id: str) -> None:
        """Delete an expense by its ID."""
        before = len(self.expenses)
        self.expenses = [e for e in self.expenses if e.id != expense_id]
        # ↑ keep every expense EXCEPT the one with this id
        if len(self.expenses) == before:             # nothing removed?
            raise KeyError(f"No expense with id {expense_id}")
        self._save()

    def filter(self, month: str | None = None,
               category: str | None = None) -> list[Expense]:
        """Return expenses, optionally filtered by month ("2026-12") and/or category."""
        result = self.expenses
        if month:
            result = [e for e in result if e.date.startswith(month)]
        if category:
            result = [e for e in result if e.category == Category(category)]
        return sorted(result, key=lambda e: e.date)  # sort by date
        # lambda = a tiny one-line function: "given e, return e.date"

    # ---------- Analysis ----------
    def total(self, month: str | None = None) -> float:
        return sum(e.amount for e in self.filter(month=month))

    def by_category(self, month: str | None = None) -> dict[str, float]:
        """Total spent per category, e.g. {"food": 120.5, "fun": 40.0}."""
        totals = defaultdict(float)                  # missing keys start at 0.0
        for e in self.filter(month=month):
            totals[e.category.value] += e.amount
        return dict(totals)

    # ---------- Budgets ----------
    def set_budget(self, category: str, amount: float) -> None:
        Category(category)                           # validates the category name
        if amount <= 0:
            raise ValueError("Budget must be positive")
        self.budgets[category] = amount
        self._save()

    def budget_status(self, month: str) -> list[dict]:
        """For each budget: spent, limit, % used, and whether it's exceeded."""
        spent = self.by_category(month)
        status = []
        for cat, limit in self.budgets.items():      # .items() = (key, value) pairs
            used = spent.get(cat, 0.0)               # .get = value, or 0 if missing
            status.append({
                "category": cat,
                "spent": used,
                "limit": limit,
                "percent": round(used / limit * 100, 1),
                "exceeded": used > limit,
            })
        return status

    # ---------- Export ----------
    def export_csv(self, path: str, month: str | None = None) -> int:
        """Export expenses to a CSV file. Returns how many rows were written."""
        rows = self.filter(month=month)
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["id", "date", "category", "amount", "description"]
            )                                    # DictWriter = writes dicts as CSV rows
            writer.writeheader()                 # first line: column names
            for e in rows:
                writer.writerow(e.to_dict())
        return len(rows)