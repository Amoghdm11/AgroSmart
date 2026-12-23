import importlib.util
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


def load_module(module_name, filename):
    path = os.path.join(BASE_DIR, filename)
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sec_a = load_module("sec_a", "1.py")
sec_b = load_module("sec_b", "2.py")
sec_c = load_module("sec_c", "3.py")
sec_d = load_module("sec_d", "4.py")
sec_e = load_module("sec_e", "5.py")


def adapt_crops_for_section_b(crops):
    adapted = []
    for c in crops:
        adapted.append({
            "id": str(c.get("crop_id", "")).strip().upper(),
            "name": c.get("crop_name", "Unknown"),
            "actual": float(c.get("actual_yield", 0) or 0),
        })
    return adapted


def get_low_stock_summary():
    try:
        stock_data = sec_e.load_data()
        return sec_e.low_stock_text(stock_data)
    except (json.JSONDecodeError, OSError):
        return "--- LOW STOCK ---\nCould not read stock data."


def print_main_menu():
    print("\n========================================")
    print("              AGRISMART")
    print("     SMART AGRICULTURE MANAGEMENT")
    print("========================================")
    print("")
    print("              MAIN MENU")
    print("")
    print("  1. Crop Management")
    print("  2. Agricultural Expense Management")
    print("  3. Agricultural Analytics")
    print("  4. Reports and Data Management")
    print("  5. Farm Input Stock Management")
    print("  6. Exit")
    print("")
    print("========================================")


def main():
    crops = sec_d.load_crops()
    expenses = sec_d.load_expenses()

    while True:
        print_main_menu()
        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            sec_a.crop_management_menu(crops)
            sec_d.save_crops(crops)

        elif choice == "2":
            adapted_crops = adapt_crops_for_section_b(crops)
            sec_b.expense_menu(adapted_crops, expenses)
            sec_d.save_expenses(expenses)

        elif choice == "3":
            sec_c.analytics_menu(crops, expenses)

        elif choice == "4":
            sec_d.reports_menu(crops, expenses=expenses, low_stock_fn=get_low_stock_summary)

        elif choice == "5":
            sec_d.save_crops(crops)
            sec_e.stock_menu()

        elif choice == "6":
            sec_d.save_crops(crops)
            sec_d.save_expenses(expenses)
            print("\nAll data saved. Thank you for using AgriSmart. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting AgriSmart. Goodbye!")
