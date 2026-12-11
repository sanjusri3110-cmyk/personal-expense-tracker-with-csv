# Personal Expense Tracker (CSV)

A beginner-friendly command-line program that records daily expenses by category, saves them to a CSV file so they survive restarts, and shows totals per category.

Built for InternCircle Python Programming, Project 03.

## Features

- **Add** expenses (date, category, description, amount) with input validation
- **View** all expenses in a tidy table
- **Filter** by category or by month
- **Summary**: total per category, grand total, and the biggest single expense
- Data is saved to `expenses.csv` and reloaded every time you start the program
- If `expenses.csv` is missing, the program creates it with the header row

## Requirements

- Python 3.10 or newer
- No installs needed (uses only the built-in `csv`, `datetime`, `math`, `collections` and `pathlib` modules)

## How to run

```bash
python expense_tracker.py
```

On some systems use `python3 expense_tracker.py`.

## Menu

```
===== Expense Tracker =====
1. Add expense
2. View all expenses
3. Filter expenses
4. Summary
5. Quit
```

## Categories

Food, Travel, Study, Bills, Fun (choose by number or by name).

## Validation rules

| Field | Rule |
|---|---|
| Date | Must be a real date in `YYYY-MM-DD`. Press Enter for today. |
| Category | Must be one of the five categories. |
| Description | Cannot be empty. |
| Amount | Must be a number greater than zero. Negative values are rejected. |

## Example `expenses.csv`

```csv
date,category,description,amount
2026-10-02,Food,Breakfast at cafe,85.00
2026-10-04,Food,Lunch,120.50
2026-10-06,Travel,Bus pass,300.00
2026-11-07,Study,Online course,999.00
```

The included `expenses.csv` has 13 made-up rows across October and November 2026. No real bank details are used.

## Example summary output

```
Category            Total
-------------------------
Study             1449.00
Food              1431.50
Bills             1079.00
Travel             800.00
Fun                570.00
-------------------------
GRAND TOTAL       5269.50

Biggest single expense: 999.00 (Online course, Study, 2026-11-07)
```

## How it works

- `ensure_file()`, `save_expense()`, `load_expenses()` handle storage with `csv.DictWriter` / `csv.DictReader`. Files are opened with `newline=""` as the csv module recommends (important on Windows).
- Amounts are stored as text in the file and converted to `float` when calculating.
- Damaged rows (for example, a hand-edited bad date) are skipped with a warning instead of crashing the program.
- The month filter matches the first seven characters of the date (`YYYY-MM`).
- The CSV is stored next to the script, so it is found no matter which folder you run from.

## Testing checklist

- [x] Add at least ten expenses across two months
- [x] Quit and restart: all data is still there
- [x] Invalid dates, empty descriptions and negative amounts are rejected
- [x] Filter by category and by month works
- [x] Summary shows totals per category and a grand total

## Project files

- `expense_tracker.py` - the program
- `expenses.csv` - sample data (made up)
- `README.md` - this file
