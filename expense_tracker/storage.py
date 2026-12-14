import json                       # read/write JSON
from pathlib import Path          # handle file paths

from expense_tracker.models import Expense   # our Expense class

# Default location: a "data" folder in the project
DEFAULT_PATH = Path("data/expenses.json")


class JSONStorage:
    """Save and load expenses (and budgets) from a JSON file."""

    def __init__(self, path: Path = DEFAULT_PATH):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # ↑ create the "data" folder if it doesn't exist yet

    def load(self) -> dict:
        """Read the file. If it doesn't exist yet, return empty data."""
        if not self.path.exists():
            return {"expenses": [], "budgets": {}}
        with open(self.path, "r", encoding="utf-8") as f:   # "r" = read
            return json.load(f)                             # JSON text -> Python dict

    def save(self, data: dict) -> None:
        """Write all data to the file."""
        with open(self.path, "w", encoding="utf-8") as f:   # "w" = write (overwrite)
            json.dump(data, f, indent=2)                    # Python dict -> JSON text
            # indent=2 = nicely formatted, readable file

    def load_expenses(self) -> list[Expense]:
        """Load the expenses as a list of Expense objects."""
        return [Expense.from_dict(d) for d in self.load()["expenses"]]
        # ↑ list comprehension: build a list in one line
        #   = for each dict d in the file, create an Expense

    def load_budgets(self) -> dict[str, float]:
        """Load the budgets, e.g. {"food": 300.0}."""
        return self.load()["budgets"]

    def save_all(self, expenses: list[Expense], budgets: dict[str, float]) -> None:
        """Save the expenses and budgets together."""
        self.save({
            "expenses": [e.to_dict() for e in expenses],   # Expense objects -> dicts
            "budgets": budgets,
        })