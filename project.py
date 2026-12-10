import csv
import os
from datetime import datetime

LF = "lost_items.csv"
FF = "found_items.csv"


def load(file):
    if not os.path.exists(file):
        return []

    with open(file, "r", newline="") as f:
        return list(csv.DictReader(f))


def save(file, data):
    if not data:
        return

    with open(file, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)


def get_date():
    while True:
        d = input("Date (YYYY-MM-DD): ").strip()

        try:
            datetime.strptime(d, "%Y-%m-%d")
            return d
        except ValueError:
            print("Invalid date.")


def add_item(kind):
    file = LF if kind == "Lost" else FF
    data = load(file)

    p = "L" if kind == "Lost" else "F"
    n = len(data) + 1
    item_id = p + str(n).zfill(3)

    print("\n--- Report", kind, "Item ---")

    name = input("Item name: ").strip()
    cat = input("Category: ").strip()
    loc = input("Location: ").strip()
    desc = input("Description: ").strip()
    date = get_date()
    contact = input("Contact: ").strip()

    if not name or not cat or not loc or not desc or not contact:
        print("All fields are required.")
        return

    row = {
        "id": item_id,
        "name": name,
        "category": cat,
        "location": loc,
        "date": date,
        "description": desc,
        "contact": contact,
        "status": kind
    }

    data.append(row)
    save(file, data)

    print("\nItem successfully registered.")
    print("Item ID:", item_id)


def display(data):
    if not data:
        print("No records found.")
        return

    for x in data:
        print("-" * 45)
        print("ID         :", x["id"])
        print("Name       :", x["name"])
        print("Category   :", x["category"])
        print("Location   :", x["location"])
        print("Date       :", x["date"])
        print("Description:", x["description"])
        print("Contact    :", x["contact"])
        print("Status     :", x["status"])


def search():
    lost = load(LF)
    found = load(FF)

    all_items = lost + found

    print("\n1. Search by name")
    print("2. Search by category")
    print("3. Search by location")
    print("4. Search by status")

    ch = input("Choice: ")

    key = {
        "1": "name",
        "2": "category",
        "3": "location",
        "4": "status"
    }.get(ch)

    if not key:
        print("Invalid choice.")
        return

    value = input("Enter search value: ").lower()

    result = [
        x for x in all_items
        if value in x[key].lower()
    ]

    display(result)


def similarity(a, b):
    a = set(a.lower().split())
    b = set(b.lower().split())

    if not a or not b:
        return 0

    return len(a & b) / len(a | b)


def match_items():
    lost = load(LF)
    found = load(FF)

    if not lost or not found:
        print("Both lost and found records are required.")
        return

    print("\n===== POSSIBLE MATCHES =====")

    matches = []

    for l in lost:
        for f in found:

            score = 0

            if l["name"].lower() == f["name"].lower():
                score += 30

            if l["category"].lower() == f["category"].lower():
                score += 20

            if l["location"].lower() == f["location"].lower():
                score += 20

            score += int(
                similarity(
                    l["description"],
                    f["description"]
                ) * 20
            )

            if l["date"] == f["date"]:
                score += 10

            if score >= 40:
                matches.append((score, l, f))

    matches.sort(reverse=True, key=lambda x: x[0])

    if not matches:
        print("No possible matches found.")
        return

    for score, l, f in matches:

        print("\n-----------------------------")
        print("Match Score:", score, "%")
        print("Lost Item :", l["id"], "-", l["name"])
        print("Found Item:", f["id"], "-", f["name"])

        if score >= 80:
            print("Level     : Strong Match")
        elif score >= 60:
            print("Level     : Possible Match")
        else:
            print("Level     : Weak Match")


def update_status():
    item_id = input("Enter item ID: ").upper()

    for file in [LF, FF]:

        data = load(file)

        for x in data:

            if x["id"] == item_id:

                print("\nCurrent status:", x["status"])

                print("1. Claimed")
                print("2. Returned")
                print("3. Still Lost")
                print("4. Still Found")

                ch = input("Choose: ")

                status = {
                    "1": "Claimed",
                    "2": "Returned",
                    "3": "Lost",
                    "4": "Found"
                }.get(ch)

                if status:
                    x["status"] = status
                    save(file, data)
                    print("Status updated.")
                else:
                    print("Invalid choice.")

                return

    print("Item not found.")


def statistics():
    lost = load(LF)
    found = load(FF)

    all_items = lost + found

    print("\n===== STATISTICS =====")
    print("Total Lost Items :", len(lost))
    print("Total Found Items:", len(found))
    print("Total Records    :", len(all_items))

    returned = sum(
        1 for x in all_items
        if x["status"] == "Returned"
    )

    claimed = sum(
        1 for x in all_items
        if x["status"] == "Claimed"
    )

    print("Returned Items   :", returned)
    print("Claimed Items    :", claimed)

    categories = {}

    for x in all_items:
        c = x["category"].title()
        categories[c] = categories.get(c, 0) + 1

    print("\nCategory Analysis:")

    for c, n in sorted(
        categories.items(),
        key=lambda x: x[1],
        reverse=True
    ):
        print(c, ":", n)


def remove_item():
    item_id = input("Enter item ID to remove: ").upper()

    for file in [LF, FF]:

        data = load(file)

        new_data = [
            x for x in data
            if x["id"] != item_id
        ]

        if len(new_data) != len(data):

            save(file, new_data)

            print("Item removed successfully.")
            return

    print("Item not found.")


def report():
    lost = load(LF)
    found = load(FF)

    all_items = lost + found

    print("\n===== SYSTEM REPORT =====")

    print("Total records:", len(all_items))

    if all_items:

        locations = {}

        for x in all_items:
            locations[x["location"]] = \
                locations.get(x["location"], 0) + 1

        print("\nMost reported locations:")

        places = sorted(
            locations.items(),
            key=lambda x: x[1],
            reverse=True
        )

        for place, count in places:
            print(place, ":", count)

    print("\nReport generated successfully.")


def menu():
    while True:

        print("\n")
        print("=" * 45)
        print("       CAMPUS LOST & FOUND SYSTEM")
        print("=" * 45)

        print("1. Report Lost Item")
        print("2. Report Found Item")
        print("3. Search Items")
        print("4. Find Possible Matches")
        print("5. Update Item Status")
        print("6. View Statistics")
        print("7. Generate System Report")
        print("8. Remove Item")
        print("9. View All Lost Items")
        print("10. View All Found Items")
        print("0. Exit")

        ch = input("\nEnter choice: ")

        if ch == "1":
            add_item("Lost")

        elif ch == "2":
            add_item("Found")

        elif ch == "3":
            search()

        elif ch == "4":
            match_items()

        elif ch == "5":
            update_status()

        elif ch == "6":
            statistics()

        elif ch == "7":
            report()

        elif ch == "8":
            remove_item()

        elif ch == "9":
            display(load(LF))

        elif ch == "10":
            display(load(FF))

        elif ch == "0":
            print("Thank you!")
            break

        else:
            print("Invalid choice.")


menu()