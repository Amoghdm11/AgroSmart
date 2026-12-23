def num(prompt, min_val=0.0, allow_zero=True):
    while True:
        try:
            val = float(input(prompt).strip())
            if allow_zero and val >= min_val:
                return val
            elif not allow_zero and val > min_val:
                return val
            else:
                if allow_zero:
                    print(f"Enter a number >= {min_val}.")
                else:
                    print(f"Enter a number > {min_val}.")
        except ValueError:
            print("Invalid number. Try again.")


def find_crop(crops, crop_id):
    target = crop_id.strip().upper()
    for c in crops:
        if c["crop_id"].strip().upper() == target:
            return c
    return None


def read_season(prompt, allow_blank=False):
    valid = ("Kharif", "Rabi", "Zaid")
    while True:
        s = input(prompt).strip().title()
        if allow_blank and s == "":
            return ""
        if s in valid:
            return s
        print("Invalid season. Choose only Kharif, Rabi, or Zaid.")


def add_crop(crops):
    print("\n--- Add Crop ---")
    while True:
        cid = input("Crop ID (e.g. C001): ").strip().upper()
        if cid == "":
            print("Crop ID cannot be empty.")
        elif not (cid.startswith("C") and cid[1:].isdigit() and int(cid[1:]) > 0):
            print("Invalid Crop ID. Start with 'C' followed by a positive number (e.g. C001, C002).")
        elif find_crop(crops, cid) != None:
            print("Crop ID already exists.")
        else:
            break

    while True:
        name = input("Crop Name: ").strip().title()
        if name != "":
            break
        print("Crop Name cannot be empty.")

    season = read_season("Season (Kharif/Rabi/Zaid): ")

    area = num("Land Area (acres): ", 0.0, False)
    exp_yield = num("Expected Yield (kg): ", 0.0, True)
    act_yield = num("Actual Yield (kg, 0 if not harvested): ", 0.0, True)
    price = num("Selling Price per kg (Rs, 0 if unknown): ", 0.0, True)

    crops.append({
        "crop_id": cid,
        "crop_name": name,
        "season": season,
        "land_area": area,
        "expected_yield": exp_yield,
        "actual_yield": act_yield,
        "selling_price_per_kg": price,
    })
    print(f"Crop '{name}' ({cid}) added.")


def display_all_crops(crops):
    print("\n--- All Registered Crops ---")
    if len(crops) == 0:
        print("No crops registered.")
        return

    for c in crops:
        print(
            f"{c['crop_id']} | {c['crop_name']} | {c['season']} | "
            f"Area: {c['land_area']} ac | Exp: {c['expected_yield']} kg | "
            f"Act: {c['actual_yield']} kg | Price: Rs {c['selling_price_per_kg']}/kg"
        )


def search_crops(crops):
    print("\n--- Search Crops ---")
    if len(crops) == 0:
        print("No crops registered.")
        return

    q = input("Enter Crop ID or Name: ").strip().lower()
    if q == "":
        print("Search text cannot be empty.")
        return

    matches = []
    for c in crops:
        if q in c["crop_id"].lower() or q in c["crop_name"].lower():
            matches.append(c)

    if len(matches) == 0:
        print("No matching crops found.")
        return

    for c in matches:
        print(
            f"{c['crop_id']} | {c['crop_name']} | {c['season']} | "
            f"Area: {c['land_area']} ac | Exp: {c['expected_yield']} kg | "
            f"Act: {c['actual_yield']} kg"
        )


def update_crop(crops):
    print("\n--- Update Crop ---")
    if len(crops) == 0:
        print("No crops registered.")
        return

    cid = input("Enter Crop ID to update: ").strip()
    c = find_crop(crops, cid)
    if c == None:
        print("Crop not found.")
        return

    print("Leave blank to keep current value.")
    name = input(f"Crop Name [{c['crop_name']}]: ").strip()
    if name != "":
        c["crop_name"] = name.title()

    season = read_season(f"Season (Kharif/Rabi/Zaid) [{c['season']}]: ", True)
    if season != "":
        c["season"] = season

    raw_area = input(f"Land Area (acres) [{c['land_area']}]: ").strip()
    if raw_area != "":
        try:
            val = float(raw_area)
            if val > 0:
                c["land_area"] = val
            else:
                print("Invalid Land Area, keeping old value.")
        except ValueError:
            print("Invalid Land Area, keeping old value.")

    raw_exp = input(f"Expected Yield (kg) [{c['expected_yield']}]: ").strip()
    if raw_exp != "":
        try:
            val = float(raw_exp)
            if val >= 0:
                c["expected_yield"] = val
            else:
                print("Invalid Expected Yield, keeping old value.")
        except ValueError:
            print("Invalid Expected Yield, keeping old value.")

    raw_act = input(f"Actual Yield (kg) [{c['actual_yield']}]: ").strip()
    if raw_act != "":
        try:
            val = float(raw_act)
            if val >= 0:
                c["actual_yield"] = val
            else:
                print("Invalid Actual Yield, keeping old value.")
        except ValueError:
            print("Invalid Actual Yield, keeping old value.")

    raw_price = input(f"Selling Price per kg (Rs) [{c['selling_price_per_kg']}]: ").strip()
    if raw_price != "":
        try:
            val = float(raw_price)
            if val >= 0:
                c["selling_price_per_kg"] = val
            else:
                print("Invalid Selling Price, keeping old value.")
        except ValueError:
            print("Invalid Selling Price, keeping old value.")

    print(f"Crop '{c['crop_id']}' updated.")


def delete_crop(crops):
    print("\n--- Delete Crop ---")
    if len(crops) == 0:
        print("No crops registered.")
        return

    cid = input("Enter Crop ID to delete: ").strip()
    c = find_crop(crops, cid)
    if c == None:
        print("Crop not found.")
        return

    confirm = input(f"Delete '{c['crop_name']}' ({c['crop_id']})? (y/n): ").strip().lower()
    if confirm == "y":
        crops.remove(c)
        print("Crop deleted.")
    else:
        print("Cancelled.")


def display_season_wise_crops(crops):
    print("\n--- Season-Wise Crops ---")
    if len(crops) == 0:
        print("No crops registered.")
        return

    grouped = {}
    for c in crops:
        s = c["season"]
        if s not in grouped:
            grouped[s] = []
        grouped[s].append(c)

    for season, items in grouped.items():
        total_area = 0.0
        for i in items:
            total_area = total_area + i["land_area"]

        print(f"\n{season} ({len(items)} crop(s), Total Area: {total_area:.2f} ac):")
        for i in items:
            print(f"  - {i['crop_id']}: {i['crop_name']} | Exp: {i['expected_yield']} kg | Act: {i['actual_yield']} kg")


def crop_management_menu(crops):
    while True:
        print("\n=== Section A: Crop Management ===")
        print("1. Add Crop")
        print("2. Display All Crops")
        print("3. Search Crop")
        print("4. Update Crop")
        print("5. Delete Crop")
        print("6. Season-Wise Crops")
        print("0. Back to Main Menu")
        ch = input("Enter your choice (0-6): ").strip()

        if ch == "1":
            add_crop(crops)
        elif ch == "2":
            display_all_crops(crops)
        elif ch == "3":
            search_crops(crops)
        elif ch == "4":
            update_crop(crops)
        elif ch == "5":
            delete_crop(crops)
        elif ch == "6":
            display_season_wise_crops(crops)
        elif ch == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    crops = []
    crop_management_menu(crops)
