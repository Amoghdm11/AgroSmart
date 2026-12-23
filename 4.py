\
\
\
\


import csv
import json
import math
import os
import shutil
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CROPS_FILE = os.path.join(DATA_DIR, "crops.csv")

CROP_FIELDS = [
    "crop_id",
    "crop_name",
    "season",
    "land_area",
    "expected_yield",
    "actual_yield",
    "selling_price_per_kg",
]


def ensure_data_dir():

    os.makedirs(DATA_DIR, exist_ok=True)


def to_amount(value, name):
    number = float(value or 0)
    if not math.isfinite(number) or number < 0:
        raise ValueError(f"{name} must be zero or more, got {value}")
    return number


def backup_file(filepath):
    try:
        shutil.copy(filepath, filepath + ".bak")
        print(f"A backup was saved as {filepath}.bak")
    except OSError as error:
        print(f"Warning: could not create a backup ({error}).")


def load_crops(filepath=CROPS_FILE):

    ensure_data_dir()
    if not os.path.exists(filepath):
        return []

    crops = []
    bad_rows = 0
    try:

        with open(filepath, mode="r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames and not set(CROP_FIELDS) <= set(reader.fieldnames):
                raise ValueError("column headings are missing or wrong")

            for row in reader:
                try:
                    crop = {field: (row[field] or "").strip() for field in CROP_FIELDS}
                    if not crop["crop_id"] or not crop["crop_name"]:
                        raise ValueError("Crop ID and Crop Name are required")
                    for field in CROP_FIELDS[3:]:
                        crop[field] = to_amount(crop[field], field)
                    crops.append(crop)
                except ValueError as error:
                    bad_rows += 1
                    print(f"Warning: skipped line {reader.line_num} of the CSV ({error}).")
    except (OSError, ValueError, csv.Error) as error:
        print(f"Warning: Could not read {filepath} ({error}).")
        backup_file(filepath)
        return []

    if bad_rows:
        backup_file(filepath)
    return crops


def save_crops(crops, filepath=CROPS_FILE):

    ensure_data_dir()
    with open(filepath, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CROP_FIELDS)
        writer.writeheader()
        for crop in crops:
            writer.writerow({field: crop.get(field, "") for field in CROP_FIELDS})


EXPENSES_FILE = os.path.join(DATA_DIR, "expenses.json")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


def load_expenses(filepath=EXPENSES_FILE):

    ensure_data_dir()
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, mode="r", encoding="utf-8") as file:
            records = json.load(file)
        if not isinstance(records, list):
            raise ValueError("expected a list of expense records")
    except ValueError as error:
        backup = filepath + ".bak"
        os.replace(filepath, backup)
        print(f"Warning: {filepath} is damaged ({error}). Saved a copy as {backup}.")
        return []
    except OSError as error:
        print(f"Warning: Could not read {filepath} ({error}).")
        return []

    expenses = []
    bad_records = 0
    for record in records:
        try:
            crop_id = str(record["crop_id"]).strip().upper()
            if not crop_id:
                raise ValueError("crop_id is empty")
            amount = to_amount(record["amount"], "amount")
            expenses.append({**record, "crop_id": crop_id, "amount": amount})
        except (KeyError, TypeError, ValueError) as error:
            bad_records += 1
            print(f"Warning: skipped expense {record} ({type(error).__name__}: {error})")

    if bad_records:
        backup_file(filepath)
    return expenses


def save_expenses(expenses, filepath=EXPENSES_FILE):

    ensure_data_dir()
    with open(filepath, mode="w", encoding="utf-8") as file:
        json.dump(expenses, file, indent=4)


WIDTH = 80


def get_status(production, price, net):
    if production == 0:
        return "Not harvested"
    if price == 0:
        return "Price missing"
    if net > 0:
        return "Profit"
    if net < 0:
        return "Loss"
    return "Break-even"


def build_profit_loss(crops, expenses):

    spent = {}
    for expense in expenses:
        crop_id = expense["crop_id"]
        spent[crop_id] = spent.get(crop_id, 0) + expense["amount"]

    rows = []
    for crop in crops:
        cost = spent.get(crop["crop_id"].upper(), 0)
        revenue = crop["actual_yield"] * crop["selling_price_per_kg"]
        net = revenue - cost
        rows.append({
            "crop_id": crop["crop_id"],
            "crop_name": crop["crop_name"],
            "season": crop["season"],
            "production_kg": crop["actual_yield"],
            "revenue": revenue,
            "expenses": cost,
            "net": net,
            "status": get_status(crop["actual_yield"], crop["selling_price_per_kg"], net),
        })


    rows.sort(key=lambda row: row["net"], reverse=True)
    return rows


def total(rows, column):
    return sum(row[column] for row in rows)


def format_profit_loss(rows):
    header = (f"{'ID':<7}{'Crop':<14}{'Season':<9}{'Revenue':>12}"
              f"{'Expenses':>12}{'Net':>12}  {'Status'}")
    lines = [header, "-" * WIDTH]

    for row in rows:

        lines.append(
            f"{row['crop_id']:<7.6}{row['crop_name']:<14.13}{row['season']:<9.8}"
            f"{row['revenue']:>12,.2f}{row['expenses']:>12,.2f}"
            f"{row['net']:>12,.2f}  {row['status']}"
        )

    lines.append("-" * WIDTH)
    lines.append(
        f"{'TOTAL':<30}{total(rows, 'revenue'):>12,.2f}"
        f"{total(rows, 'expenses'):>12,.2f}{total(rows, 'net'):>12,.2f}"
    )
    return "\n".join(lines)


def heading(title):
    return ["", title, "-" * WIDTH]


def build_text_report(crops, expenses):
    rows = build_profit_loss(crops, expenses)
    revenue = total(rows, "revenue")
    all_expenses = sum(expense["amount"] for expense in expenses)
    unmatched = all_expenses - total(rows, "expenses")

    lines = [
        "=" * WIDTH,
        "AGRISMART - SUMMARY REPORT".center(WIDTH),
        f"Generated on {datetime.now():%d-%m-%Y at %H:%M}".center(WIDTH),
        "=" * WIDTH,
    ]

    lines += heading("OVERVIEW (amounts in Rs)")
    lines += [
        f"Total Crops      : {len(crops)}",
        f"Total Production : {total(rows, 'production_kg'):,.2f} kg",
        f"Total Revenue    : {revenue:,.2f}",
        f"Total Expenses   : {all_expenses:,.2f}",
        f"Overall Net      : {revenue - all_expenses:,.2f}",
    ]

    lines += heading("PROFITABILITY")
    for status in ["Profit", "Loss", "Break-even", "Not harvested", "Price missing"]:
        count = sum(1 for row in rows if row["status"] == status)
        if count:
            lines.append(f"{status:<17}: {count} crop(s)")

    profitable = [row for row in rows if row["status"] == "Profit"]
    losses = [row for row in rows if row["status"] == "Loss"]
    if profitable:
        lines.append(f"Most Profitable  : {profitable[0]['crop_name']} ({profitable[0]['net']:,.2f})")
    if losses:
        lines.append(f"Biggest Loss     : {losses[-1]['crop_name']} ({losses[-1]['net']:,.2f})")

    lines += heading("CROP-WISE PROFIT AND LOSS")
    lines.append(format_profit_loss(rows) if rows else "No crops registered.")

    if not expenses:
        lines.append("\nNote: No expenses recorded yet, so net values do not include any costs.")
    if unmatched > 0.005:
        lines.append(f"\nNote: Rs {unmatched:,.2f} of expenses belong to unregistered crops.")

    lines.append("=" * WIDTH)
    return "\n".join(lines) + "\n"


def save_report(filename, content):
    path = os.path.join(REPORTS_DIR, filename)
    try:
        os.makedirs(REPORTS_DIR, exist_ok=True)
        with open(path, mode="w", newline="", encoding="utf-8") as file:
            if filename.endswith(".csv"):
                writer = csv.DictWriter(file, fieldnames=list(content[0]))
                writer.writeheader()
                writer.writerows(content)
            else:
                file.write(content)
        print(f"\nSaved to {path}")
    except OSError as error:
        print(f"\nCould not save ({error}). Close the file if it is open.")


def show_profit_loss(crops):
    if not crops:
        print("No crops registered yet.")
        return
    rows = build_profit_loss(crops, load_expenses())
    print("\nCROP-WISE PROFIT AND LOSS (amounts in Rs)\n" + "-" * WIDTH)
    print(format_profit_loss(rows))
    save_report("profit_loss.csv", rows)


def generate_text_report(crops, extra_section=""):
    report = build_text_report(crops, load_expenses())
    if extra_section:
        report = report.rstrip() + "\n\n" + extra_section.strip() + "\n" + ("=" * WIDTH) + "\n"
    print("\n" + report)
    save_report("agrismart_report.txt", report)


def reports_menu(crops, expenses=None, low_stock_fn=None):
    while True:
        print("\n=== Section D: Reports & Data Management ===")
        print("1. Save Crop Details (CSV)")
        print("2. Store Agricultural Expenses (JSON)")
        print("3. Load Previously Saved Crop Records")
        print("4. Crop-Wise Profit & Loss Report")
        print("5. Generate Text Report")
        print("0. Back to Main Menu")

        choice = input("Enter your choice (0-5): ").strip()
        try:
            if choice == "1":
                save_crops(crops)
                print(f"{len(crops)} crop record(s) saved to {CROPS_FILE}")
            elif choice == "2":
                if expenses is not None:
                    save_expenses(expenses)
                    print(f"{len(expenses)} expense record(s) saved to {EXPENSES_FILE}")
                else:
                    loaded = load_expenses()

                    if not os.path.exists(EXPENSES_FILE):
                        save_expenses(loaded)
                    print(f"{len(loaded)} valid expense record(s) in {EXPENSES_FILE}")
            elif choice == "3":

                crops[:] = load_crops()
                print(f"Loaded {len(crops)} crop record(s).")
            elif choice == "4":
                show_profit_loss(crops)
            elif choice == "5":
                extra = low_stock_fn() if low_stock_fn else ""
                generate_text_report(crops, extra_section=extra)
            elif choice == "0":
                break
            else:
                print("Invalid choice. Please enter a number from 0 to 5.")
        except OSError as error:
            print(f"File error: {error}. Close the file if it is open and try again.")
        except KeyError as error:
            print(f"Data error: a record is missing the field {error}.")
        except (TypeError, ValueError) as error:
            print(f"Data error: {error}")


if __name__ == "__main__":
    reports_menu(load_crops())
