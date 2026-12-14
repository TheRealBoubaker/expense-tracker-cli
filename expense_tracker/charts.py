from pathlib import Path
import matplotlib
matplotlib.use("Agg")            # "Agg" = draw to a file, without opening a window
import matplotlib.pyplot as plt  # pyplot = the plotting tools; "plt" is the usual nickname


def plot_by_category(totals: dict[str, float], title: str, out: Path) -> Path:
    """Save a bar chart + pie chart of spending per category as a PNG image."""
    if not totals:
        raise ValueError("No data to plot for this period")

    categories = list(totals.keys())      # e.g. ["food", "fun"]
    amounts = list(totals.values())       # e.g. [312.5, 40.0]

    # One figure with 2 charts side by side (1 row, 2 columns)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Left: bar chart
    ax1.bar(categories, amounts, color="#4C72B0")
    ax1.set_title("Spending by category")
    ax1.set_ylabel("Amount (TND)")

    # Right: pie chart. autopct shows the % on each slice
    ax2.pie(amounts, labels=categories, autopct="%1.0f%%", startangle=90)
    ax2.set_title("Share of total")

    fig.suptitle(title, fontsize=14, fontweight="bold")   # main title
    fig.tight_layout()                                     # avoid overlapping text
    fig.savefig(out, dpi=150)                              # dpi = image quality
    plt.close(fig)                                         # free memory
    return Path(out)