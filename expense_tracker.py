"""Personal Expense Tracker with CSV.

Record daily expenses, save them to expenses.csv so they survive restarts,
view / filter them, and see totals per category.

Run:  python expense_tracker.py
Needs Python 3.10+ and only the standard library.
"""

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# The CSV lives next to this script, so it is found no matter where you run from.
FILE = Path(__file__).with_name("expenses.csv")
FIELDS = ["date", "category", "description", "amount"]
CATEGORIES = ["Food", "Travel", "Study", "Bills", "Fun"]
DATE_FORMAT = "%Y-%m-%d"


# --------------------------------------------------------------------------
# Storage helpers
# --------------------------------------------------------------------------
def ensure_file():
    """Create expenses.csv with the header row if it does not exist."""
    if not FILE.exists():
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()


def save_expense(row):
    """Append one expense (a dict with the four FIELDS) to the CSV file."""
    ensure_file()
    with open(FILE, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow(row)


def load_expenses():
    """Read every valid expense from the CSV and return a list of dicts.

    Rows that are damaged (bad date, bad amount, missing fields) are skipped
    and counted, so one bad line never crashes the program.
    """
    if not FILE.exists():
        return []

    expenses = []
    skipped = 0
    with open(FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                datetime.strptime(row["date"], DATE_FORMAT)
                amount = float(row["amount"])
                if not math.isfinite(amount) or amount < 0:
                    raise ValueError("bad amount")
                expenses.append(
                    {
                        "date": row["date"],
                        "category": row["category"].strip(),
                        "description": row["description"].strip(),
                        "amount": amount,  # numbers for calculating
                    }
                )
            except (KeyError, TypeError, ValueError, AttributeError):
                skipped += 1

    if skipped:
        print(f"(Warning: skipped {skipped} damaged row(s) in {FILE.name})")
    return expenses


# --------------------------------------------------------------------------
# Input helpers (validate at the moment of reading)
# --------------------------------------------------------------------------
def ask_date():
    """Ask for a date in YYYY-MM-DD. Press Enter for today."""
    while True:
        text = input("Date (YYYY-MM-DD, Enter = today): ").strip()
        if not text:
            return datetime.now().strftime(DATE_FORMAT)
        try:
            # strftime normalises things like 2026-1-5 to 2026-01-05
            return datetime.strptime(text, DATE_FORMAT).strftime(DATE_FORMAT)
        except ValueError:
            print("  Invalid date. Use YYYY-MM-DD, e.g. 2026-10-04.")


def ask_category():
    """Let the user pick a category by number or by name."""
    print("Categories: " + ", ".join(f"{i}) {c}" for i, c in enumerate(CATEGORIES, 1)))
    while True:
        text = input("Category (number or name): ").strip()
        if text.isdigit() and 1 <= int(text) <= len(CATEGORIES):
            return CATEGORIES[int(text) - 1]
        for c in CATEGORIES:
            if text.lower() == c.lower():
                return c
        print("  Please choose one of the listed categories.")


def ask_description():
    while True:
        text = input("Description: ").strip()
        if text:
            return text
        print("  Description cannot be empty.")


def ask_amount():
    while True:
        text = input("Amount: ").strip()
        try:
            amount = float(text)
        except ValueError:
            print("  Enter a number, e.g. 120.50.")
            continue
        if not math.isfinite(amount):
            print("  Enter a real number.")
        elif amount < 0:
            print("  Amount cannot be negative.")
        elif amount == 0:
            print("  Amount must be greater than zero.")
        else:
            return round(amount, 2)


# --------------------------------------------------------------------------
# Features
# --------------------------------------------------------------------------
def add_expense():
    print("\n--- Add expense ---")
    row = {
        "date": ask_date(),
        "category": ask_category(),
        "description": ask_description(),
        "amount": f"{ask_amount():.2f}",
    }
    save_expense(row)
    print(f"Saved: {row['date']} | {row['category']} | {row['description']} | {row['amount']}")


def print_table(expenses):
    """Print expenses in a tidy table, oldest first."""
    if not expenses:
        print("No expenses to show.")
        return

    expenses = sorted(expenses, key=lambda e: e["date"])
    desc_width = max(11, min(30, max(len(e["description"]) for e in expenses)))
    line = "-" * (4 + 12 + 10 + desc_width + 12 + 8)

    print(f"{'#':>3} {'Date':<11} {'Category':<9} {'Description':<{desc_width}} {'Amount':>10}")
    print(line)
    for i, e in enumerate(expenses, 1):
        desc = e["description"]
        if len(desc) > desc_width:
            desc = desc[: desc_width - 3] + "..."
        print(f"{i:>3} {e['date']:<11} {e['category']:<9} {desc:<{desc_width}} {e['amount']:>10.2f}")
    print(line)
    print(f"{len(expenses)} expense(s), total {sum(e['amount'] for e in expenses):.2f}")


def view_all():
    print("\n--- All expenses ---")
    print_table(load_expenses())


def filter_expenses():
    print("\n--- Filter expenses ---")
    print("1) By category")
    print("2) By month")
    choice = input("Choose 1 or 2: ").strip()
    expenses = load_expenses()

    if choice == "1":
        category = ask_category()
        results = [e for e in expenses if e["category"].lower() == category.lower()]
        print(f"\nCategory: {category}")
    elif choice == "2":
        while True:
            month = input("Month (YYYY-MM): ").strip()
            try:
                datetime.strptime(month, "%Y-%m")
                break
            except ValueError:
                print("  Invalid month. Use YYYY-MM, e.g. 2026-10.")
        # match the first seven characters of the date
        results = [e for e in expenses if e["date"][:7] == month]
        print(f"\nMonth: {month}")
    else:
        print("Invalid choice.")
        return

    print_table(results)


def totals_by_category(expenses):
    totals = defaultdict(float)
    for e in expenses:
        totals[e["category"]] += e["amount"]
    return dict(totals)


def show_summary():
    print("\n--- Summary ---")
    expenses = load_expenses()
    if not expenses:
        print("No expenses recorded yet.")
        return

    totals = totals_by_category(expenses)
    print(f"{'Category':<12} {'Total':>12}")
    print("-" * 25)
    for category, total in sorted(totals.items(), key=lambda item: item[1], reverse=True):
        print(f"{category:<12} {total:>12.2f}")
    print("-" * 25)
    print(f"{'GRAND TOTAL':<12} {sum(totals.values()):>12.2f}")

    biggest = max(expenses, key=lambda e: e["amount"])
    print(
        f"\nBiggest single expense: {biggest['amount']:.2f} "
        f"({biggest['description']}, {biggest['category']}, {biggest['date']})"
    )
    print(f"Number of expenses: {len(expenses)}")


# --------------------------------------------------------------------------
# Menu
# --------------------------------------------------------------------------
MENU = """
===== Expense Tracker =====
1. Add expense
2. View all expenses
3. Filter expenses
4. Summary
5. Quit
"""


def main():
    ensure_file()
    actions = {"1": add_expense, "2": view_all, "3": filter_expenses, "4": show_summary}

    while True:
        print(MENU)
        choice = input("Choose an option (1-5): ").strip()
        if choice == "5":
            print("Goodbye! Your expenses are saved in", FILE.name)
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid option. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
