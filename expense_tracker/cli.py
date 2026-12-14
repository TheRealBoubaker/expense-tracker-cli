import argparse                                  # reads terminal commands
from datetime import date

from rich.console import Console                 # colored printing
from rich.table import Table                     # pretty tables

from expense_tracker.models import Category
from expense_tracker.tracker import Tracker
from expense_tracker.charts import plot_by_category

console = Console()
CATEGORIES = [c.value for c in Category]         # ["food", "transport", ...]


def current_month() -> str:
    return date.today().strftime("%Y-%m")        # e.g. "2026-12"


def make_bar(percent: float, width: int = 10) -> str:
    """Text progress bar, e.g. ██████░░░░ for 60%."""
    filled = min(int(percent // 10), width)      # cap at 10 blocks
    return "█" * filled + "░" * (width - filled)


# ---------- One function per command ----------
def cmd_add(t: Tracker, args) -> None:
    e = t.add(args.amount, args.category, args.description, args.date)
    console.print(f"[green]✔ Added[/green] {e.amount:.2f} TND · {e.category.value} "
                  f"· id [bold]{e.id}[/bold]")
    # Automatic alert if this expense pushes its category over budget
    for s in t.budget_status(e.date[:7]):        # e.date[:7] = "2026-12"
        if s["category"] == e.category.value and s["exceeded"]:
            console.print(f"[bold red]⚠ Budget exceeded for {s['category']}: "
                          f"{s['spent']:.2f} / {s['limit']:.2f} TND[/bold red]")


def cmd_list(t: Tracker, args) -> None:
    expenses = t.filter(month=args.month, category=args.category)
    if not expenses:
        console.print("[yellow]No expenses found.[/yellow]")
        return
    table = Table(title="Expenses")
    table.add_column("ID", style="dim")
    table.add_column("Date")
    table.add_column("Category", style="cyan")
    table.add_column("Description")
    table.add_column("Amount (TND)", justify="right", style="green")
    for e in expenses:
        table.add_row(e.id, e.date, e.category.value, e.description, f"{e.amount:.2f}")
    table.add_section()                           # separator line
    table.add_row("", "", "", "[bold]Total[/bold]",
                  f"[bold]{sum(e.amount for e in expenses):.2f}[/bold]")
    console.print(table)


def cmd_delete(t: Tracker, args) -> None:
    t.delete(args.id)
    console.print(f"[green]✔ Deleted[/green] {args.id}")


def cmd_summary(t: Tracker, args) -> None:
    month = args.month or current_month()
    totals = t.by_category(month)
    if not totals:
        console.print(f"[yellow]No expenses in {month}.[/yellow]")
        return
    grand_total = sum(totals.values())

    table = Table(title=f"Summary · {month}")
    table.add_column("Category", style="cyan")
    table.add_column("Spent (TND)", justify="right")
    table.add_column("Share", justify="right")
    # sorted(..., reverse=True) = biggest spending first
    for cat, amount in sorted(totals.items(), key=lambda x: x[1], reverse=True):
        table.add_row(cat, f"{amount:.2f}", f"{amount / grand_total * 100:.0f}%")
    table.add_section()
    table.add_row("[bold]Total[/bold]", f"[bold]{grand_total:.2f}[/bold]", "100%")
    console.print(table)

    status = t.budget_status(month)
    if status:
        btable = Table(title="Budgets")
        btable.add_column("Category", style="cyan")
        btable.add_column("Progress")
        btable.add_column("Spent / Limit", justify="right")
        for s in status:
            # Color: red if over, yellow if 80%+, green otherwise
            color = "red" if s["exceeded"] else "yellow" if s["percent"] >= 80 else "green"
            btable.add_row(
                s["category"],
                f"[{color}]{make_bar(s['percent'])} {s['percent']}%[/{color}]",
                f"{s['spent']:.2f} / {s['limit']:.2f}",
            )
        console.print(btable)


def cmd_budget(t: Tracker, args) -> None:
    t.set_budget(args.category, args.amount)
    console.print(f"[green]✔ Budget set:[/green] {args.category} = {args.amount:.2f} TND/month")


def cmd_chart(t: Tracker, args) -> None:
    month = args.month or current_month()
    out = plot_by_category(t.by_category(month), f"Spending · {month}", args.output)
    console.print(f"[green]✔ Chart saved to[/green] {out}")


def cmd_export(t: Tracker, args) -> None:
    n = t.export_csv(args.output, args.month)
    console.print(f"[green]✔ Exported {n} expenses to[/green] {args.output}")


# ---------- Define the commands and their arguments ----------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker", description="Track your expenses from the terminal."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add", help="Add an expense")
    p.add_argument("amount", type=float)                     # type=float converts text to number
    p.add_argument("category", choices=CATEGORIES)           # only allowed values
    p.add_argument("description", nargs="?", default="")     # nargs="?" = optional
    p.add_argument("--date", help="YYYY-MM-DD (default: today)")  # -- = optional flag
    p.set_defaults(func=cmd_add)                             # which function to run

    p = sub.add_parser("list", help="List expenses")
    p.add_argument("--month", help="YYYY-MM")
    p.add_argument("--category", choices=CATEGORIES)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("delete", help="Delete an expense by ID")
    p.add_argument("id")
    p.set_defaults(func=cmd_delete)

    p = sub.add_parser("summary", help="Monthly summary + budgets")
    p.add_argument("--month", help="YYYY-MM (default: current month)")
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser("budget", help="Set a monthly budget for a category")
    p.add_argument("category", choices=CATEGORIES)
    p.add_argument("amount", type=float)
    p.set_defaults(func=cmd_budget)

    p = sub.add_parser("chart", help="Save a spending chart as PNG")
    p.add_argument("--month", help="YYYY-MM (default: current month)")
    p.add_argument("--output", default="spending.png")
    p.set_defaults(func=cmd_chart)

    p = sub.add_parser("export", help="Export expenses to CSV")
    p.add_argument("--month", help="YYYY-MM")
    p.add_argument("--output", default="expenses.csv")
    p.set_defaults(func=cmd_export)

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)       # read what the user typed
    tracker = Tracker()
    try:
        args.func(tracker, args)                 # run the matching cmd_ function
    except (ValueError, KeyError) as err:        # catch our own errors nicely
        console.print(f"[bold red]Error:[/bold red] {err}")
        raise SystemExit(1)                      # exit code 1 = "something failed"