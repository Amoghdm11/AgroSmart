import csv
import json
import os


def num(value):
    try:
        v = float(value)
        return v if v >= 0 else 0.0
    except (TypeError, ValueError):
        return 0.0


def top_three_crops(crops):
    if not crops:
        print("\nNo crop data.")
        return []
    top3 = sorted(crops, key=lambda c: num(c.get("actual_yield", 0)), reverse=True)[:3]
    print("\n--- Top 3 Crops by Production ---")
    for i, c in enumerate(top3, 1):
        print(f"{i}. {c.get('crop_name', 'Unknown')} ({c.get('crop_id', '-')}) - {num(c.get('actual_yield', 0)):.2f} kg")
    return top3


def calculate_total_expenses(expenses):
    if not expenses:
        print("\nTotal Expenses: Rs 0.00")
        return 0.0
    total = round(sum(num(e.get("amount", 0)) for e in expenses), 2)
    print(f"\n--- Total Agricultural Expenses ---\nTotal: Rs {total:.2f}")
    return total


def find_most_profitable_crop(crops, expenses):
    if not crops:
        print("\nNo crop data.")
        return None
    profits = [
        {
            "crop_id": str(c.get("crop_id", "")).strip().upper(),
            "crop_name": c.get("crop_name", "Unknown"),
            "profit": round((num(c["revenue"]) if c.get("revenue") is not None else num(c.get("actual_yield", 0)) * num(c.get("selling_price_per_kg", c.get("selling_price", 0)))) - sum(num(e.get("amount", 0)) for e in expenses if str(e.get("crop_id", "")).strip().upper() == str(c.get("crop_id", "")).strip().upper()), 2),
        }
        for c in crops
    ]
    best = max(profits, key=lambda p: p["profit"])
    print(f"\n--- Most Profitable Crop ---\n{best['crop_name']} ({best['crop_id']}) | Profit: Rs {best['profit']:.2f}")
    return best


def calculate_average_yield(crops):
    if not crops:
        print("\nNo crop data.")
        return 0.0
    total_yield = sum(num(c.get("actual_yield", 0)) for c in crops)
    total_area = sum(num(c.get("land_area", 0)) for c in crops)
    avg_crop = total_yield / len(crops)
    avg_acre = total_yield / total_area if total_area > 0 else 0.0
    print(f"\n--- Average Crop Yield ---\nPer Crop : {avg_crop:.2f} kg\nPer Acre : {avg_acre:.2f} kg/acre")
    return round(avg_crop, 2)


def season_wise_summary(crops):
    if not crops:
        print("\nNo crop data.")
        return {}
    summary = {}
    for c in crops:
        s = str(c.get("season", "Unknown")).strip().title() or "Unknown"
        d = summary.setdefault(s, {"count": 0, "area": 0.0, "expected": 0.0, "actual": 0.0})
        d["count"], d["area"], d["expected"], d["actual"] = d["count"] + 1, d["area"] + num(c.get("land_area", 0)), d["expected"] + num(c.get("expected_yield", 0)), d["actual"] + num(c.get("actual_yield", 0))
    print("\n--- Season-Wise Summary ---")
    for s, d in summary.items():
        print(f"{s}: {d['count']} crop(s) | Area: {d['area']:.2f} ac | Expected: {d['expected']:.2f} kg | Actual: {d['actual']:.2f} kg")
    return summary


def compare_expected_actual_yield(crops):
    if not crops:
        print("\nNo crop data.")
        return []
    print("\n--- Expected vs Actual Yield ---")
    results = []
    for c in crops:
        exp, act = num(c.get("expected_yield", 0)), num(c.get("actual_yield", 0))
        diff = act - exp
        status = "Above" if diff > 0 else ("Below" if diff < 0 else "On Target")
        print(f"{c.get('crop_name', 'Unknown')} ({c.get('crop_id', '-')}): Exp {exp:.2f} | Act {act:.2f} | Diff {diff:+.2f} ({status})")
        results.append({"crop_id": c.get("crop_id", "-"), "expected": exp, "actual": act, "diff": diff, "status": status})
    return results


def analytics_menu(crops, expenses):
    actions = {
        "1": lambda: top_three_crops(crops),
        "2": lambda: calculate_total_expenses(expenses),
        "3": lambda: find_most_profitable_crop(crops, expenses),
        "4": lambda: calculate_average_yield(crops),
        "5": lambda: season_wise_summary(crops),
        "6": lambda: compare_expected_actual_yield(crops),
    }
    while True:
        print("\n=== Section C: Agricultural Analytics ===\n1. Top 3 Crops\n2. Total Expenses\n3. Most Profitable Crop\n4. Average Yield\n5. Season Summary\n6. Expected vs Actual\n0. Back to Main Menu")
        ch = input("Enter your choice (0-6): ").strip()
        if ch == "0":
            break
        elif ch in actions:
            actions[ch]()
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    crops_path = os.path.join(base_dir, "data", "crops.csv")
    expenses_path = os.path.join(base_dir, "data", "expenses.json")
    loaded_crops = list(csv.DictReader(open(crops_path, "r", newline="", encoding="utf-8-sig"))) if os.path.exists(crops_path) else []
    loaded_expenses = json.load(open(expenses_path, "r", encoding="utf-8")) if os.path.exists(expenses_path) else []
    analytics_menu(loaded_crops, loaded_expenses)
