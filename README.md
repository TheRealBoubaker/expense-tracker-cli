# 💰 Expense Tracker CLI

![tests](https://github.com/TheRealBoubaker/expense-tracker-cli/actions/workflows/tests.yml/badge.svg)
![python](https://img.shields.io/badge/python-3.12%20|%203.13%20|%203.14-blue)
![coverage](https://img.shields.io/badge/coverage-86%25-brightgreen)

A command-line app to track your daily expenses, set monthly budgets per category, and visualize your spending — built with clean, tested, object-oriented Python.

![Spending chart](docs/demo-chart.png)

## ✨ Features

- **Add, list, filter and delete** expenses by month or category
- **Monthly budgets** with automatic alerts when a category goes over its limit
- **Colored summary tables** with budget progress bars (powered by `rich`)
- **Charts**: bar + pie spending breakdown saved as PNG (`matplotlib`)
- **CSV export** to open your data in Excel or Google Sheets
- **Persistent storage** in JSON

## 🚀 Installation

```bash
git clone https://github.com/TheRealBoubaker/expense-tracker-cli.git
cd expense-tracker-cli
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 🧑‍💻 Usage

```bash
python -m expense_tracker budget food 300            # set a monthly budget
python -m expense_tracker add 250 food "groceries"   # add an expense
python -m expense_tracker add 45 transport "taxi" --date 2026-12-10
python -m expense_tracker list --month 2026-12       # list expenses
python -m expense_tracker summary                    # totals + budget status
python -m expense_tracker chart                      # save spending.png
python -m expense_tracker export                     # save expenses.csv
python -m expense_tracker --help                     # all commands
```

## 🏗️ Project structure

```
expense_tracker/
├── models.py     # Expense dataclass + Category enum (validation)
├── storage.py    # JSON persistence layer
├── tracker.py    # Business logic: filters, totals, budgets, export
├── charts.py     # matplotlib charts
├── cli.py        # argparse commands + rich output
└── __main__.py   # entry point
tests/            # 17 pytest tests (models, logic, CLI)
```

**Design choices**

- **Separation of concerns:** each module has a single responsibility.
- **Composition:** `Tracker` receives a storage object, so the backend (JSON, SQLite...) can be swapped without touching the logic.
- **Validation at the model level:** invalid amounts or categories are rejected immediately.

## 🧪 Tests

```bash
pytest --cov=expense_tracker --cov-report=term-missing
```

17 tests, 86% coverage. They run automatically on every push with GitHub Actions on Python 3.12, 3.13 and 3.14.

## 🛠️ Tech stack

Python · argparse · dataclasses · Enum · rich · matplotlib · pytest · pytest-cov · GitHub Actions

## 📌 Roadmap

- [ ] SQLite storage backend
- [ ] Recurring expenses
- [ ] Multi-currency support

## 👤 Author

**Anis Boubaker** — [GitHub](https://github.com/TheRealBoubaker)