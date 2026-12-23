import csv
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STOCK_FILE = os.path.join(BASE_DIR, "data", "stock.json")
CROP_FILE = os.path.join(BASE_DIR, "data", "crops.csv")
REPORT_FILE = os.path.join(BASE_DIR, "reports", "agrismart_report.txt")
TYPES = ("seed", "fertilizer", "pesticide")


def load_data():

    try:
        with open(STOCK_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if type(data) is not dict:
            return {"inputs": {}, "usage": []}
        if "inputs" not in data or type(data["inputs"]) is not dict:
            data["inputs"] = {}
        if "usage" not in data or type(data["usage"]) is not list:
            data["usage"] = []
        return data
    except FileNotFoundError:
        return {"inputs": {}, "usage": []}


def save_data(data):

    os.makedirs(os.path.dirname(STOCK_FILE), exist_ok=True)
    with open(STOCK_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def load_crops():

    crops = {}
    try:
        with open(CROP_FILE, "r", newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                crop_id = (row.get("Crop ID") or row.get("crop_id") or "").strip().upper()
                if crop_id:
                    crops[crop_id] = {
                        "Crop ID": crop_id,
                        "Crop Name": (row.get("Crop Name") or row.get("crop_name") or "").strip(),
                        "Season": (row.get("Season") or row.get("season") or "Unknown").strip(),
                        "Land Area": row.get("Land Area") or row.get("land_area") or 0,
                    }
    except FileNotFoundError:
        print("No crop file found. Register crops first.")
    return crops


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value != "":
            return value
        print("This cannot be empty.")


def read_number(prompt, allow_zero=True):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            print("Enter numbers only.")
            continue


        if value != value or value == float("inf") or value == float("-inf"):
            print("Enter a valid finite number.")
            continue

        if allow_zero and value >= 0.0:
            return value
        if not allow_zero and value > 0.0:
            return value

        if allow_zero:
            print("Enter a non-negative number.")
        else:
            print("Enter a positive number.")


def read_date(prompt):
    while True:
        value = input(prompt).strip()
        try:
            datetime.strptime(value, "%d-%m-%Y")
            return value
        except ValueError:
            print("Use the format DD-MM-YYYY.")


def add_input(data):
    item_id = read_text("Item ID: ").upper()
    if item_id in data["inputs"]:
        print("Item ID already exists.")
        return

    name = read_text("Name: ").title()
    item_type = read_text("Type (seed/fertilizer/pesticide): ").lower()
    if item_type not in TYPES:
        print("Invalid type. Choose seed, fertilizer, or pesticide.")
        return

    unit = read_text("Unit (kg/litre/packet): ").lower()
    quantity = read_number("Quantity in stock: ", allow_zero=True)
    reorder = read_number("Reorder level: ", allow_zero=True)

    data["inputs"][item_id] = {
        "name": name,
        "type": item_type,
        "unit": unit,
        "quantity": quantity,
        "reorder": reorder,
    }
    save_data(data)
    print("Input added.")


def record_usage(data):
    crops = load_crops()
    crop_id = read_text("Crop ID: ").upper()
    if crop_id not in crops:
        print("Rejected: crop is not registered.")
        return

    item_id = read_text("Item ID: ").upper()
    if item_id not in data["inputs"]:
        print("Rejected: input not found.")
        return

    item = data["inputs"][item_id]
    date = read_date("Date (DD-MM-YYYY): ")
    qty = read_number(f"Quantity used ({item['unit']}): ", allow_zero=False)

    if qty > item["quantity"]:
        print(f"Rejected: only {item['quantity']} {item['unit']} in stock.")
        return

    item["quantity"] = round(item["quantity"] - qty, 3)
    season = crops[crop_id].get("Season", "Unknown").strip().title()
    if season == "":
        season = "Unknown"

    data["usage"].append({
        "crop_id": crop_id,
        "season": season,
        "item_id": item_id,
        "date": date,
        "quantity": qty,
    })
    save_data(data)
    print(f"Recorded. Remaining: {item['quantity']} {item['unit']}")


def get_low_stock(data):
    low_items = []
    for item_id, details in data["inputs"].items():
        if details["quantity"] <= details["reorder"]:
            low_items.append((item_id, details))
    return low_items


def low_stock_text(data):
    lines = ["--- LOW STOCK ---"]
    low_items = get_low_stock(data)
    if len(low_items) == 0:
        lines.append("No items need reordering.")
    else:
        for item_id, d in low_items:
            lines.append(
                f"{item_id} {d['name']}: {d['quantity']} {d['unit']} "
                f"(reorder level {d['reorder']})"
            )
    return "\n".join(lines)


def total_by(data, field):
    totals = {}
    for u in data["usage"]:
        group_val = u.get(field, "Unknown")
        item_id = u.get("item_id", "")
        qty = float(u.get("quantity", 0.0))
        key = (group_val, item_id)
        totals[key] = totals.get(key, 0.0) + qty
    return totals


def show_totals(data):
    if len(data["usage"]) == 0:
        print("No usage recorded.")
        return

    groups = [("Crop-wise", "crop_id"), ("Season-wise", "season")]
    for title, field in groups:
        print(f"\n{title} usage")
        totals = total_by(data, field)
        for key in sorted(totals.keys()):
            group_name, item_id = key
            qty = totals[key]
            if item_id in data["inputs"]:
                name = data["inputs"][item_id]["name"]
                unit = data["inputs"][item_id]["unit"]
            else:
                name = item_id
                unit = "units"
            print(f"{group_name} | {name} | {round(qty, 3)} {unit}")


def highest_fertilizer(data):
    crops = load_crops()
    totals_by_unit = {}

    for u in data["usage"]:
        item_id = u.get("item_id")
        crop_id = u.get("crop_id")
        if item_id not in data["inputs"] or crop_id not in crops:
            continue

        item = data["inputs"][item_id]
        if item.get("type") == "fertilizer":
            unit = item["unit"]
            qty = float(u.get("quantity", 0.0))
            if unit not in totals_by_unit:
                totals_by_unit[unit] = {}
            totals_by_unit[unit][crop_id] = totals_by_unit[unit].get(crop_id, 0.0) + qty

    if len(totals_by_unit) == 0:
        print("No fertilizer usage recorded.")
        return

    for unit, crop_totals in totals_by_unit.items():
        best_crop_id = None
        best_rate = -1.0

        for crop_id, total_qty in crop_totals.items():
            try:
                area = float(crops[crop_id]["Land Area"])
                if area <= 0.0:
                    print(f"Invalid land area for {crop_id}; skipped.")
                    continue
                rate = total_qty / area
                if rate > best_rate:
                    best_rate = rate
                    best_crop_id = crop_id
            except (KeyError, TypeError, ValueError, ZeroDivisionError):
                print(f"Invalid land area for {crop_id}; skipped.")

        if best_crop_id is not None:
            crop_name = crops[best_crop_id].get("Crop Name", best_crop_id).strip()
            print(f"{crop_name} ({best_crop_id}): {best_rate:.2f} {unit} per unit area")


def write_report(data):

    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, "a", encoding="utf-8") as f:
        f.write("\n" + low_stock_text(data) + "\n")
    print("Low-stock section added to", REPORT_FILE)


def stock_menu():
    try:
        data = load_data()
    except json.JSONDecodeError:
        print(STOCK_FILE, "is damaged. Fix it before continuing.")
        return

    while True:
        print("\n=== Section E: Farm Input Stock Management ===")
        print("1. Add Farm Input")
        print("2. Record Input Usage")
        print("3. Display Reorder List (Low Stock)")
        print("4. Input Usage Totals (Crop & Season)")
        print("5. Highest Fertilizer Usage per Unit Area")
        print("6. Append Low-Stock Section to Report")
        print("0. Back to Main Menu")
        choice = input("Enter your choice (0-6): ").strip()

        if choice == "1":
            add_input(data)
        elif choice == "2":
            record_usage(data)
        elif choice == "3":
            print(low_stock_text(data))
        elif choice == "4":
            show_totals(data)
        elif choice == "5":
            highest_fertilizer(data)
        elif choice == "6":
            write_report(data)
        elif choice == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    stock_menu()
