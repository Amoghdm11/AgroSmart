import json
from datetime import datetime


categories = ["Seeds", "Fertilizers", "Pesticides", "Labour"]


def read_number(message):

    while True:
        try:
            value = float(input(message).strip())
            if not 0 <= value < float("inf"):
                raise ValueError("Number must be zero or more.")
            return value
        except ValueError as error:
            print("Error:", error)


def read_date():

    while True:
        date = input("Enter date (DD-MM-YYYY): ").strip()
        try:
            parsed_date = datetime.strptime(date, "%d-%m-%Y")
            if parsed_date.strftime("%d-%m-%Y") != date:
                raise ValueError("Write the date as DD-MM-YYYY.")
            return date
        except ValueError as error:
            print("Error:", error)


def select_crop(crops):

    if len(crops) == 0:
        print("No crops registered. Add a crop first.")
        return None

    print("\nAvailable crops:")
    for crop in crops:
        print(crop["id"], "-", crop["name"])

    while True:
        crop_id = input("Enter Crop ID (Enter to cancel): ").strip().upper()
        if crop_id == "":
            return None

        try:
            for crop in crops:
                if crop["id"] == crop_id:
                    return crop
            raise KeyError(crop_id)
        except KeyError:
            print("Error: Crop not found. Enter an ID such as C1.")


def expense_details(crop_id):
    print("1. Seeds  2. Fertilizers  3. Pesticides  4. Labour")
    while True:
        category = input("Enter category name or number (0 to cancel): ").strip().title()

        if category == "0":
            return None


        if category in ["1", "2", "3", "4"]:
            category = categories[int(category) - 1]

        try:
            if category not in categories:
                raise ValueError("Select one of the four categories.")
            break
        except ValueError as error:
            print("Error:", error)

    date = read_date()
    amount = round(read_number("Enter amount (Rs): "), 2)

    fertilizer_kg = 0
    if category == "Fertilizers":
        fertilizer_kg = read_number("Fertilizer used (kg): ")


    expense = {
        "crop_id": crop_id,
        "category": category,
        "date": date,
        "amount": amount,
        "fertilizer_kg": fertilizer_kg
    }
    return expense


def add_expense(crops, expenses):
    crop = select_crop(crops)
    if crop is not None:
        expense = expense_details(crop["id"])
        if expense is not None:
            expenses.append(expense)
            print("Expense added successfully.")


def display_expenses(expenses):
    if len(expenses) == 0:
        print("No expenses recorded.")

    else:
        print("No. | Crop ID | Category | Date | Amount | Fertilizer used")

    for i in range(len(expenses)):
        expense = expenses[i]
        print(i + 1, "|", expense["crop_id"], "|", expense["category"],
              "|", expense["date"], "| Rs", expense["amount"],
              "| Fertilizer:", expense["fertilizer_kg"], "kg")


def crop_cost(crop_id, expenses):
    total = 0
    for expense in expenses:
        if expense["crop_id"] == crop_id:
            total = total + expense["amount"]
    return round(total, 2)


def total_expenses(crops, expenses):
    if len(crops) == 0:
        print("No crops registered.")
        return

    for crop in crops:
        total = crop_cost(crop["id"], expenses)
        print(crop["id"], crop["name"], "- Total expenses: Rs", format(total, ".2f"))


def update_expense(expenses):
    display_expenses(expenses)

    if len(expenses) == 0:
        return

    while True:
        choice = input("Enter expense number to update (0 to cancel): ").strip()

        if choice == "0":
            return

        try:
            index = int(choice) - 1
            if not 0 <= index < len(expenses):
                raise IndexError
            break
        except (ValueError, IndexError):
            print("Error: Choose an expense number from the list.")


    crop_id = expenses[index]["crop_id"]
    print("Editing expense", index + 1, "for", crop_id)
    new_expense = expense_details(crop_id)

    if new_expense is not None:
        expenses[index] = new_expense
        print("Expense updated successfully.")
    else:
        print("Update cancelled. Original expense unchanged.")


def highest_expense(crops, expenses):
    if len(crops) == 0 or len(expenses) == 0:
        print("No expense data available.")
        return


    recorded_ids = []
    for expense in expenses:
        if expense["crop_id"] not in recorded_ids:
            recorded_ids.append(expense["crop_id"])

    highest = -1

    for crop in crops:
        if crop["id"] in recorded_ids:
            total = crop_cost(crop["id"], expenses)
            if total > highest:
                highest = total

    if highest == -1:
        print("No expense data for registered crops.")
        return

    print("Crop(s) with the highest production expenses:")


    for crop in crops:
        if crop["id"] in recorded_ids:
            if crop_cost(crop["id"], expenses) == highest:
                print(crop["id"], crop["name"], "- Rs", format(highest, ".2f"))


def cost_per_unit(crops, expenses):
    if len(crops) == 0:
        print("No crops registered.")
        return

    for crop in crops:
        total = crop_cost(crop["id"], expenses)
        production = crop["actual"]

        if production > 0:
            cost = total / production
            print(crop["id"], crop["name"], "- Cost per kg: Rs", format(cost, ".2f"))
        else:

            print(crop["id"], crop["name"], "- Cost per kg: N/A (no actual yield)")


def expense_menu(crops, expenses):
    while True:
        print("\n=== Section B: Agricultural Expense Management ===")
        print("1. Add Expense")
        print("2. Display Expense Records")
        print("3. Calculate Total Expenses for Each Crop")
        print("4. Update Expense Record")
        print("5. Highest Production Expenses")
        print("6. Cost per kg of Production")
        print("0. Back to Main Menu")
        choice = input("Enter your choice (0-6): ").strip()

        try:
            if choice not in ["0", "1", "2", "3", "4", "5", "6"]:
                raise ValueError("Invalid choice. Enter a number from 0 to 6.")
        except ValueError as error:
            print("Error:", error)
            continue

        if choice == "1":
            add_expense(crops, expenses)
        elif choice == "2":
            display_expenses(expenses)
        elif choice == "3":
            total_expenses(crops, expenses)
        elif choice == "4":
            update_expense(expenses)
        elif choice == "5":
            highest_expense(crops, expenses)
        elif choice == "6":
            cost_per_unit(crops, expenses)
        elif choice == "0":
            break


if __name__ == "__main__":
    crops = [
        {"id": "C1", "name": "Rice", "actual": 900},
        {"id": "C2", "name": "Wheat", "actual": 800},
        {"id": "C3", "name": "Maize", "actual": 700}
    ]


    try:
        with open("demo_expenses.json", "r") as file:
            expenses = json.load(file)
    except FileNotFoundError:
        expenses = []

    except json.JSONDecodeError:
        print("Demo expense file is invalid. Fix or rename it before running again.")
        raise SystemExit


    if len(expenses) == 0:
        samples = [
            ("C1", "Seeds", "01-12-2026", 5000, 0),
            ("C2", "Fertilizers", "05-12-2026", 3000, 50),
            ("C3", "Pesticides", "10-12-2026", 1500, 0),
            ("C1", "Labour", "15-12-2026", 4000, 0)
        ]
        keys = ["crop_id", "category", "date", "amount", "fertilizer_kg"]
        expenses = [dict(zip(keys, row)) for row in samples]
        print("Sample data loaded.")

    try:
        expense_menu(crops, expenses)
    except (KeyboardInterrupt, EOFError):
        print("\nExiting expense management.")

    with open("demo_expenses.json", "w") as file:
        json.dump(expenses, file, indent=4)

    print("Demo expenses saved. Thank you!")
