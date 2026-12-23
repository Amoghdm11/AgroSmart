# AgriSmart - Smart Agriculture & Crop Management System
# Standard Python modules only. No external packages are needed.

import csv
import json

# Each list contains dictionaries (one dictionary for each record).s
crops = []
expenses = []

# CSV column names
fields = ["id", "name", "season", "area", "expected", "actual", "price"]


# ---------------- INPUT AND FILE HANDLING ----------------

def number(message, minimum=0):
    # Repeat until the user enters a valid number.
    while True:
        try:
            value = float(input(message))
            if minimum <= value < float("inf"):
                return value
        except ValueError:
            pass
        print("Enter a valid number (minimum", minimum, ").")


def load_data():
    # Missing files are normal when running for the first time.
    try:
        with open("crops.csv", "r") as file:
            reader = csv.DictReader(file)
            for crop in reader:
                # CSV stores all values as text; convert numbers back.
                for key in ["area", "expected", "actual", "price"]:
                    crop[key] = float(crop[key])
                crops.append(crop)
    except FileNotFoundError:
        pass

    try:
        with open("expenses.json", "r") as file:
            expenses.extend(json.load(file))
    except FileNotFoundError:
        pass


def save_data():
    with open("crops.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(crops)

    with open("expenses.json", "w") as file:
        json.dump(expenses, file, indent=4)


# ---------------- CROP MANAGEMENT ----------------

def find_crop(crop_id):
    for crop in crops:
        if crop["id"] == crop_id.upper().strip():
            return crop
    return None


def select_crop():
    crop = find_crop(input("Enter Crop ID: "))
    if crop is None:
        print("Crop not found.")
    return crop


def add_crop():
    crop_id = input("Crop ID: ").strip().upper()
    if crop_id == "" or find_crop(crop_id) is not None:
        print("Enter a unique, non-empty Crop ID.")
        return

    crop = {
        "id": crop_id,
        "name": input("Crop name: ").strip(),
        "season": input("Season (Kharif/Rabi/Zaid): ").strip().title(),
        "area": number("Land area (acres): ", 0.01),
        "expected": number("Expected total yield (kg): "),
        "actual": 0.0,
        "price": 0.0
    }
    if not crop["name"] or not crop["season"]:
        print("Name and season cannot be empty.")
        return
    crops.append(crop)
    print("Crop added successfully.")


def show_crop(crop):
    print(crop["id"], "|", crop["name"], "|", crop["season"],
          "| Area:", crop["area"], "acres",
          "| Expected:", crop["expected"], "kg",
          "| Actual:", crop["actual"], "kg")


def display_crops():
    if not crops:
        print("No crops registered.")
    for crop in crops:
        show_crop(crop)


def search_crop():
    search = input("Enter Crop ID or name: ").strip().lower()
    found = False
    for crop in crops:
        if search == crop["id"].lower() or search in crop["name"].lower():
            show_crop(crop)
            found = True
    if not found:
        print("Crop not found.")


def update_crop():
    crop = select_crop()
    if crop is not None:
        # Keep the ID unchanged so expenses remain linked correctly.
        name = input("New name: ").strip()
        season = input("New season: ").strip().title()
        if not name or not season:
            print("Name and season cannot be empty.")
            return
        crop["name"] = name
        crop["season"] = season
        crop["area"] = number("New land area (acres): ", 0.01)
        crop["expected"] = number("New expected yield (kg): ")
        print("Crop updated.")


def delete_crop():
    crop = select_crop()
    if crop is not None:
        confirm = input("Delete crop AND its expenses? (yes/no): ")
        if confirm.lower() != "yes":
            return
        # A slice copy lets us safely remove records from the original list.
        for expense in expenses[:]:
            if expense["crop_id"] == crop["id"]:
                expenses.remove(expense)
        crops.remove(crop)
        print("Crop and linked expenses deleted.")


def season_crops():
    season = input("Enter season: ").strip().title()
    found = False
    for crop in crops:
        if crop["season"] == season:
            show_crop(crop)
            found = True
    if not found:
        print("No crops for this season.")


def record_production():
    crop = select_crop()
    if crop is not None:
        crop["actual"] = number("Actual total yield (kg): ")
        crop["price"] = number("Selling price (Rs/kg): ")
        print("Production and selling price updated.")


# ---------------- EXPENSE MANAGEMENT ----------------

def expense_details(crop_id):
    print("Categories: Seeds, Fertilizers, Pesticides, Labour")
    category = input("Category: ").strip().title()
    if category not in ["Seeds", "Fertilizers", "Pesticides", "Labour"]:
        print("Invalid category.")
        return None

    expense = {
        "crop_id": crop_id,
        "category": category,
        "date": input("Date (DD-MM-YYYY): "),
        "amount": number("Amount (Rs): "),
        "fertilizer_kg": 0.0
    }
    if category == "Fertilizers":
        expense["fertilizer_kg"] = number("Fertilizer used (kg): ")
    return expense


def add_expense():
    crop = select_crop()
    if crop is not None:
        expense = expense_details(crop["id"])
        if expense is not None:
            expenses.append(expense)
            print("Expense added.")


def display_expenses():
    if not expenses:
        print("No expenses recorded.")
    for i in range(len(expenses)):
        expense = expenses[i]
        print(i + 1, "|", expense["crop_id"], "|", expense["category"],
              "|", expense["date"], "| Rs", expense["amount"],
              "| Fertilizer:", expense["fertilizer_kg"], "kg")


def update_expense():
    display_expenses()
    if not expenses:
        return
    choice = input("Expense number to update: ")
    if not choice.isdigit():
        print("Invalid expense number.")
        return
    index = int(choice) - 1
    if 0 <= index < len(expenses):
        updated = expense_details(expenses[index]["crop_id"])
        if updated is not None:
            expenses[index] = updated
            print("Expense updated.")
    else:
        print("Invalid expense number.")


def crop_cost(crop_id):
    total = 0
    for expense in expenses:
        if expense["crop_id"] == crop_id:
            total += expense["amount"]
    return total


def fertilizer_used(crop_id):
    total = 0
    for expense in expenses:
        if expense["crop_id"] == crop_id:
            total += expense["fertilizer_kg"]
    return total


def expense_summary():
    if not crops:
        print("No crops registered.")
        return
    highest = crops[0]
    for crop in crops:
        cost = crop_cost(crop["id"])
        print(crop["name"], "| Total: Rs", round(cost, 2),
              "| Fertilizer used:", fertilizer_used(crop["id"]), "kg")
        if crop["actual"] > 0:
            print("  Cost per kg: Rs", round(cost / crop["actual"], 2))
        else:
            print("  Cost per kg: N/A (no production recorded)")
        if cost > crop_cost(highest["id"]):
            highest = crop
    print("Highest production expenses:", highest["name"],
          "- Rs", round(crop_cost(highest["id"]), 2))


# ---------------- AGRICULTURAL ANALYTICS ----------------

def profit(crop):
    revenue = crop["actual"] * crop["price"]
    return revenue - crop_cost(crop["id"])


def actual_yield(crop):
    return crop["actual"]


def analytics():
    if not crops:
        print("No crops registered.")
        return

    # Sort by actual production, highest first.
    ranked = sorted(crops, key=actual_yield, reverse=True)
    print("\nTop 3 crops by production:")
    for crop in ranked[:3]:
        print(crop["name"], "-", crop["actual"], "kg")

    total_expenses = 0
    total_yield = 0
    seasons = {}
    best = crops[0]
    print("\nExpected vs actual production:")
    for crop in crops:
        total_expenses += crop_cost(crop["id"])
        total_yield += crop["actual"]

        season = crop["season"]
        if season not in seasons:
            seasons[season] = 0
        seasons[season] += crop["actual"]

        difference = crop["actual"] - crop["expected"]
        print(crop["name"], "| Expected:", crop["expected"],
              "| Actual:", crop["actual"], "| Difference:", round(difference, 2), "kg")

        if profit(crop) > profit(best):
            best = crop

    print("\nTotal expenses: Rs", round(total_expenses, 2))
    print("Average production per crop:", round(total_yield / len(crops), 2), "kg")
    print("Best net result:", best["name"], "- Rs", round(profit(best), 2))
    if profit(best) <= 0:
        print("No crop has recorded a positive profit.")

    print("\nSeason-wise production:")
    for season in seasons:
        print(season, ":", seasons[season], "kg")


# ---------------- REPORTS ----------------

def profit_report():
    # Build one text report that can be printed or saved.
    report = "AGRISMART - CROP PROFIT AND LOSS REPORT\n"
    total_production = 0
    total_expenses = 0
    total_profit = 0

    for crop in crops:
        cost = crop_cost(crop["id"])
        revenue = crop["actual"] * crop["price"]
        net = profit(crop)
        status = "Profit" if net > 0 else "Loss" if net < 0 else "Break-even"
        report += f"\n{crop['id']} - {crop['name']} ({crop['season']})\n"
        report += f"Production: {crop['actual']:.2f} kg\n"
        report += f"Revenue: Rs {revenue:.2f}\n"
        report += f"Expenses: Rs {cost:.2f}\n"
        report += f"{status}: Rs {abs(net):.2f}\n"

        total_production += crop["actual"]
        total_expenses += cost
        total_profit += net

    report += "\n----------- FARM SUMMARY -----------\n"
    report += f"Total crops: {len(crops)}\n"
    report += f"Total production: {total_production:.2f} kg\n"
    report += f"Total expenses: Rs {total_expenses:.2f}\n"
    report += f"Total net profit/loss: Rs {total_profit:.2f}\n"
    return report


def generate_report():
    report = profit_report()
    print(report)
    with open("agriculture_report.txt", "w") as file:
        file.write(report)
    print("Report saved to agriculture_report.txt")


# ---------------- MAIN MENU ----------------

def main():
    load_data()
    while True:
        print("""
============ AGRISMART ============
CROP MANAGEMENT
 1. Add crop
 2. Display all crops
 3. Search crop
 4. Update crop
 5. Delete crop
 6. Season-wise crops
 7. Record actual production and selling price

EXPENSE MANAGEMENT
 8. Add expense
 9. Display expenses
10. Update expense
11. Expense and fertilizer summary

ANALYTICS AND REPORTS
12. Agricultural analytics
13. View/save profit and loss report
 0. Save and exit
===================================
""")
        choice = input("Enter your choice: ")

        if choice == "1":
            add_crop()
        elif choice == "2":
            display_crops()
        elif choice == "3":
            search_crop()
        elif choice == "4":
            update_crop()
        elif choice == "5":
            delete_crop()
        elif choice == "6":
            season_crops()
        elif choice == "7":
            record_production()
        elif choice == "8":
            add_expense()
        elif choice == "9":
            display_expenses()
        elif choice == "10":
            update_expense()
        elif choice == "11":
            expense_summary()
        elif choice == "12":
            analytics()
        elif choice == "13":
            generate_report()
        elif choice == "0":
            save_data()
            print("Data saved. Thank you for using AgriSmart!")
            break
        else:
            print("Invalid choice. Try again.")

        # Every change is saved automatically.
        save_data()


# Start the application when this file is executed.
if __name__ == "__main__":
    main()
