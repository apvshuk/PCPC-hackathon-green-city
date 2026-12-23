"""
================================================================
GREENCITY - Waste Management & Recycling Monitoring System
UE26CS151A - Hackathon Level 3, Problem Statement 7
Team members:
  - Anup Shekhar
  - Anjan Pawar
  - Annvith Korti
  - Apoorva Kumar Shukla
PES University
TEAM - MACH 4 (We "Fly" at 4 times the speed of sound - hahahahahahahaha we are the best)
================================================================
"""

import csv
import json
import os
from datetime import datetime, date
from collections import defaultdict

# ---------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------
COLLECTION_FILE = "greencity_collections.csv"
RECYCLING_FILE = "greencity_recycling.json"
REPORT_FILE = "greencity_environmental_report.txt"

WASTE_TYPES = ["Plastic", "Paper", "Metal", "Glass", "Organic"]
RECYCLABLE_TYPES = {"Plastic", "Paper", "Metal", "Glass"}
LOW_RECYCLING_THRESHOLD = 40.0   # % below which an area gets flagged

collection_records = []   # {id, area, waste_type, quantity, date, status}
recycling_logs = []       # {id, record_id, area, waste_type, quantity_recycled, date}


# ---------------------------------------------------------------
# UTILITIES
# ---------------------------------------------------------------
def banner():
    print("=" * 62)
    print("   G R E E N C I T Y  —  Civic Waste & Recycling Console")
    print("   Guideway Division | prototyped en route to IMER")
    print("=" * 62)


def rail_gauge(label, pct, width=24):
    """Render a percentage as a maglev-guideway style gauge."""
    pct = max(0.0, min(100.0, pct))
    filled = int(width * pct / 100)
    bar = "█" * filled + "░" * (width - filled)
    print(f"{label:<30}[{bar}] {pct:5.1f}%")


def get_text(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("This field can't be empty.")


def get_float(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            val = float(raw)
            if val <= 0:
                print("Enter a positive number.")
                continue
            return val
        except ValueError:
            print("Invalid number, try again.")


def get_date(prompt):
    while True:
        raw = input(f"{prompt} (YYYY-MM-DD, blank = today): ").strip()
        if raw == "":
            return date.today().isoformat()
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("Format must be YYYY-MM-DD.")


def get_waste_type(prompt="Waste Type"):
    while True:
        print(f"  Options: {', '.join(WASTE_TYPES)}")
        raw = input(f"{prompt}: ").strip().title()
        if raw in WASTE_TYPES:
            return raw
        print("Invalid type, pick from the list.")


def classify_waste(waste_type):
    return "Recyclable" if waste_type in RECYCLABLE_TYPES else "Organic / Non-Recyclable"


def next_id(prefix, items):
    nums = [int(it["id"][len(prefix):]) for it in items
            if it["id"].startswith(prefix) and it["id"][len(prefix):].isdigit()]
    return f"{prefix}{(max(nums) + 1) if nums else 1:04d}"


def find_collection(record_id):
    for rec in collection_records:
        if rec["id"] == record_id:
            return rec
    return None


# ---------------------------------------------------------------
# PERSISTENCE (D1, D2, D3)
# ---------------------------------------------------------------
def load_data():
    collection_records.clear()
    recycling_logs.clear()
    if os.path.exists(COLLECTION_FILE):
        with open(COLLECTION_FILE, newline="") as f:
            for row in csv.DictReader(f):
                row["quantity"] = float(row["quantity"])
                collection_records.append(row)
    if os.path.exists(RECYCLING_FILE):
        with open(RECYCLING_FILE) as f:
            recycling_logs.extend(json.load(f))
    print(f"Loaded {len(collection_records)} collection record(s), "
          f"{len(recycling_logs)} recycling log(s).")


def save_collections():
    with open(COLLECTION_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "area", "waste_type", "quantity", "date", "status"])
        writer.writeheader()
        writer.writerows(collection_records)
    print(f"Saved {len(collection_records)} collection record(s) -> {COLLECTION_FILE}")


def save_recycling():
    with open(RECYCLING_FILE, "w") as f:
        json.dump(recycling_logs, f, indent=2)
    print(f"Saved {len(recycling_logs)} recycling log(s) -> {RECYCLING_FILE}")


# ---------------------------------------------------------------
# A. WASTE COLLECTION MANAGEMENT
# ---------------------------------------------------------------
def add_collection_record():
    print("\n-- Add Collection Record --")
    area = get_text("Area Name: ").title()
    waste_type = get_waste_type()
    qty = get_float("Quantity (kg): ")
    coll_date = get_date("Collection Date")
    rec = {
        "id": next_id("WR", collection_records),
        "area": area,
        "waste_type": waste_type,
        "quantity": qty,
        "date": coll_date,
        "status": "Pending",
    }
    collection_records.append(rec)
    save_collections()
    print(f"Added record {rec['id']} for {area} — status: Pending.")


def display_all_records():
    if not collection_records:
        print("No collection records yet.")
        return
    print(f"\n{'ID':<8}{'Area':<20}{'Type':<10}{'Qty(kg)':>10}  {'Date':<12}{'Status'}")
    print("-" * 72)
    for r in collection_records:
        print(f"{r['id']:<8}{r['area']:<20}{r['waste_type']:<10}"
              f"{float(r['quantity']):>10.1f}  {r['date']:<12}{r['status']}")


def search_records():
    key = input("Search by Record ID or Area: ").strip().lower()
    results = [r for r in collection_records if key == r["id"].lower() or key in r["area"].lower()]
    if not results:
        print("No matching records.")
        return
    for r in results:
        print(f"{r['id']} | {r['area']} | {r['waste_type']} | {r['quantity']} kg | {r['date']} | {r['status']}")


def update_collection_record():
    rid = input("Record ID to update: ").strip().upper()
    rec = find_collection(rid)
    if not rec:
        print("Record not found.")
        return
    print("Leave a field blank to keep its current value.")
    area = input(f"Area [{rec['area']}]: ").strip()
    if area:
        rec["area"] = area.title()
    wt = input(f"Waste Type [{rec['waste_type']}] ({'/'.join(WASTE_TYPES)}): ").strip().title()
    if wt:
        if wt in WASTE_TYPES:
            rec["waste_type"] = wt
        else:
            print("Ignored — not a valid waste type.")
    qty = input(f"Quantity (kg) [{rec['quantity']}]: ").strip()
    if qty:
        try:
            new_qty = float(qty)
            if new_qty <= 0:
                raise ValueError
            rec["quantity"] = new_qty
        except ValueError:
            print("Ignored — invalid quantity.")
    dt = input(f"Collection Date [{rec['date']}] (YYYY-MM-DD): ").strip()
    if dt:
        try:
            datetime.strptime(dt, "%Y-%m-%d")
            rec["date"] = dt
        except ValueError:
            print("Ignored — invalid date format.")
    status = input(f"Status [{rec['status']}] (Pending/Collected): ").strip().title()
    if status in ("Pending", "Collected"):
        rec["status"] = status
    save_collections()
    print("Record updated.")


def identify_pending_areas():
    pending = sorted({r["area"] for r in collection_records if r["status"] == "Pending"})
    if not pending:
        print("No pending collections. All clear.")
        return
    print("Areas with pending waste collection:")
    for a in pending:
        print(" -", a)


def display_waste_type_wise():
    totals = defaultdict(float)
    for r in collection_records:
        totals[r["waste_type"]] += float(r["quantity"])
    print("\nWaste-type-wise collection:")
    for t in WASTE_TYPES:
        print(f"  {t:<10}: {totals.get(t, 0.0):>10.1f} kg  ({classify_waste(t)})")


# ---------------------------------------------------------------
# B. RECYCLING MANAGEMENT
# ---------------------------------------------------------------
def record_recyclable_material():
    rid = input("Collection Record ID to log recycling against: ").strip().upper()
    rec = find_collection(rid)
    if not rec:
        print("No such collection record.")
        return
    print(f"Record: {rec['area']} | {rec['waste_type']} | {rec['quantity']} kg | {classify_waste(rec['waste_type'])}")
    qty = get_float("Quantity recycled (kg): ")
    if qty > float(rec["quantity"]):
        print("Cannot recycle more than what was collected.")
        return
    rdate = get_date("Recycling Date")
    entry = {
        "id": next_id("RC", recycling_logs),
        "record_id": rec["id"],
        "area": rec["area"],
        "waste_type": rec["waste_type"],
        "quantity_recycled": qty,
        "date": rdate,
    }
    recycling_logs.append(entry)
    rec["status"] = "Collected"
    save_recycling()
    save_collections()
    print(f"Logged {qty} kg recycled under {entry['id']}.")


def classify_waste_menu():
    wt = get_waste_type("Waste type to classify")
    print(f"{wt} -> {classify_waste(wt)}")


def calculate_recyclable_quantity():
    recyclable = sum(float(r["quantity"]) for r in collection_records if r["waste_type"] in RECYCLABLE_TYPES)
    print(f"Total recyclable-type waste collected: {recyclable:.1f} kg")


def update_recycling_record():
    rcid = input("Recycling ID to update: ").strip().upper()
    entry = next((e for e in recycling_logs if e["id"] == rcid), None)
    if not entry:
        print("Recycling record not found.")
        return
    print(f"Current: {entry}")
    qty = input(f"New quantity recycled (kg) [{entry['quantity_recycled']}]: ").strip()
    if qty:
        try:
            new_qty = float(qty)
            if new_qty < 0:
                raise ValueError
            entry["quantity_recycled"] = new_qty
        except ValueError:
            print("Ignored — invalid value.")
    save_recycling()
    print("Recycling record updated.")


def identify_max_waste_area():
    totals = defaultdict(float)
    for r in collection_records:
        totals[r["area"]] += float(r["quantity"])
    if not totals:
        print("No data yet.")
        return
    area, qty = max(totals.items(), key=lambda kv: kv[1])
    print(f"Highest waste-generating area: {area} ({qty:.1f} kg)")


def calculate_recycling_percentage():
    recyclable_collected = sum(float(r["quantity"]) for r in collection_records if r["waste_type"] in RECYCLABLE_TYPES)
    total_recycled = sum(e["quantity_recycled"] for e in recycling_logs)
    pct = (total_recycled / recyclable_collected * 100) if recyclable_collected else 0.0
    rail_gauge("Recycling rate (of recyclables)", pct)


# ---------------------------------------------------------------
# C. ENVIRONMENTAL ANALYTICS
# ---------------------------------------------------------------
def top_3_waste_areas():
    totals = defaultdict(float)
    for r in collection_records:
        totals[r["area"]] += float(r["quantity"])
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:3]
    if not ranked:
        print("No data yet.")
        return
    print("Top 3 waste-generating areas:")
    for i, (area, qty) in enumerate(ranked, 1):
        print(f"  {i}. {area:<20} {qty:.1f} kg")


def total_waste_collected():
    total = sum(float(r["quantity"]) for r in collection_records)
    print(f"Total waste collected (all areas, all time): {total:.1f} kg")


def most_common_waste_category():
    totals = defaultdict(float)
    for r in collection_records:
        totals[r["waste_type"]] += float(r["quantity"])
    if not totals:
        print("No data yet.")
        return
    cat, qty = max(totals.items(), key=lambda kv: kv[1])
    print(f"Most common waste category (by volume): {cat} ({qty:.1f} kg)")


def average_waste_per_area():
    areas = {r["area"] for r in collection_records}
    if not areas:
        print("No data yet.")
        return
    total = sum(float(r["quantity"]) for r in collection_records)
    print(f"Average waste per area: {total/len(areas):.1f} kg across {len(areas)} area(s)")


def recyclable_vs_nonrecyclable():
    recyclable = sum(float(r["quantity"]) for r in collection_records if r["waste_type"] in RECYCLABLE_TYPES)
    nonrecyclable = sum(float(r["quantity"]) for r in collection_records if r["waste_type"] not in RECYCLABLE_TYPES)
    total = recyclable + nonrecyclable
    print("Waste composition:")
    rail_gauge("Recyclable", (recyclable / total * 100) if total else 0)
    rail_gauge("Organic / Non-Recyclable", (nonrecyclable / total * 100) if total else 0)


def areas_with_low_recycling():
    recyclable_by_area = defaultdict(float)
    recycled_by_area = defaultdict(float)
    for r in collection_records:
        if r["waste_type"] in RECYCLABLE_TYPES:
            recyclable_by_area[r["area"]] += float(r["quantity"])
    for e in recycling_logs:
        recycled_by_area[e["area"]] += e["quantity_recycled"]
    flagged = []
    for area, recyclable in recyclable_by_area.items():
        pct = (recycled_by_area.get(area, 0.0) / recyclable * 100) if recyclable else 0.0
        if pct < LOW_RECYCLING_THRESHOLD:
            flagged.append((area, pct))
    if not flagged:
        print(f"No areas below the {LOW_RECYCLING_THRESHOLD}% recycling threshold.")
        return
    print(f"Areas below {LOW_RECYCLING_THRESHOLD}% recycling rate:")
    for area, pct in sorted(flagged, key=lambda kv: kv[1]):
        rail_gauge(area, pct)


# ---------------------------------------------------------------
# D. REPORTS AND DATA MANAGEMENT
# ---------------------------------------------------------------
def generate_area_wise_report():
    if not collection_records:
        print("No data yet.")
        return
    areas = sorted({r["area"] for r in collection_records})
    print("\n=== AREA-WISE WASTE REPORT ===")
    for area in areas:
        recs = [r for r in collection_records if r["area"] == area]
        total = sum(float(r["quantity"]) for r in recs)
        recyclable = sum(float(r["quantity"]) for r in recs if r["waste_type"] in RECYCLABLE_TYPES)
        recycled = sum(e["quantity_recycled"] for e in recycling_logs if e["area"] == area)
        pending = sum(1 for r in recs if r["status"] == "Pending")
        pct = (recycled / recyclable * 100) if recyclable else 0.0
        print(f"\n{area}")
        print(f"  Records logged      : {len(recs)}")
        print(f"  Total waste         : {total:.1f} kg")
        print(f"  Pending collections : {pending}")
        rail_gauge("  Recycling rate", pct)


def generate_environmental_performance_report():
    if not collection_records:
        print("No data yet.")
        return
    total_collected = sum(float(r["quantity"]) for r in collection_records)
    recyclable_total = sum(float(r["quantity"]) for r in collection_records if r["waste_type"] in RECYCLABLE_TYPES)
    total_recycled = sum(e["quantity_recycled"] for e in recycling_logs)
    pct = (total_recycled / recyclable_total * 100) if recyclable_total else 0.0

    totals_by_area = defaultdict(float)
    totals_by_type = defaultdict(float)
    for r in collection_records:
        totals_by_area[r["area"]] += float(r["quantity"])
        totals_by_type[r["waste_type"]] += float(r["quantity"])
    top_area = max(totals_by_area.items(), key=lambda kv: kv[1])[0] if totals_by_area else "N/A"
    top_type = max(totals_by_type.items(), key=lambda kv: kv[1])[0] if totals_by_type else "N/A"
    pending = sum(1 for r in collection_records if r["status"] == "Pending")

    lines = [
        "GREENCITY — ENVIRONMENTAL PERFORMANCE REPORT",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        "-" * 50,
        f"Total records logged         : {len(collection_records)}",
        f"Total waste collected        : {total_collected:.1f} kg",
        f"Total recyclable-type waste  : {recyclable_total:.1f} kg",
        f"Total waste recycled         : {total_recycled:.1f} kg",
        f"Recycling rate (of recycles) : {pct:.1f}%",
        f"Highest waste-generating area: {top_area}",
        f"Most common waste category   : {top_type}",
        f"Pending collections          : {pending}",
        "-" * 50,
        "Roam and learn. - Team Mach 4",
    ]
    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(lines))
    print("\n" + "\n".join(lines))
    print(f"\nReport written to {REPORT_FILE}")


# ---------------------------------------------------------------
# MENUS
# ---------------------------------------------------------------
def collection_menu():
    while True:
        print("""
--- A. WASTE COLLECTION MANAGEMENT ---
1. Add collection record
2. Display all records
3. Search records (ID / Area)
4. Update a record
5. Identify areas with pending collection
6. Waste-type-wise collection summary
0. Back""")
        c = input("Choice: ").strip()
        if c == "1": add_collection_record()
        elif c == "2": display_all_records()
        elif c == "3": search_records()
        elif c == "4": update_collection_record()
        elif c == "5": identify_pending_areas()
        elif c == "6": display_waste_type_wise()
        elif c == "0": break
        else: print("Invalid choice.")


def recycling_menu():
    while True:
        print("""
--- B. RECYCLING MANAGEMENT ---
1. Record recyclable material (log a recycling event)
2. Classify a waste type
3. Calculate recyclable waste quantity
4. Update a recycling record
5. Identify area generating maximum waste
6. Calculate recycling percentage
0. Back""")
        c = input("Choice: ").strip()
        if c == "1": record_recyclable_material()
        elif c == "2": classify_waste_menu()
        elif c == "3": calculate_recyclable_quantity()
        elif c == "4": update_recycling_record()
        elif c == "5": identify_max_waste_area()
        elif c == "6": calculate_recycling_percentage()
        elif c == "0": break
        else: print("Invalid choice.")


def analytics_menu():
    while True:
        print("""
--- C. ENVIRONMENTAL ANALYTICS ---
1. Top 3 waste-generating areas
2. Total waste collected
3. Most common waste category
4. Average waste generated per area
5. Recyclable vs non-recyclable waste
6. Areas with low recycling rates
0. Back""")
        c = input("Choice: ").strip()
        if c == "1": top_3_waste_areas()
        elif c == "2": total_waste_collected()
        elif c == "3": most_common_waste_category()
        elif c == "4": average_waste_per_area()
        elif c == "5": recyclable_vs_nonrecyclable()
        elif c == "6": areas_with_low_recycling()
        elif c == "0": break
        else: print("Invalid choice.")


def reports_menu():
    while True:
        print("""
--- D. REPORTS & DATA MANAGEMENT ---
1. Save collection records (CSV)
2. Save recycling transactions (JSON)
3. Reload saved records
4. Generate area-wise waste report
5. Generate environmental performance report
0. Back""")
        c = input("Choice: ").strip()
        if c == "1": save_collections()
        elif c == "2": save_recycling()
        elif c == "3": load_data()
        elif c == "4": generate_area_wise_report()
        elif c == "5": generate_environmental_performance_report()
        elif c == "0": break
        else: print("Invalid choice.")


def main():
    banner()
    load_data()
    while True:
        print("""
========== GREENCITY MAIN MENU ==========
1. Waste Collection Management
2. Recycling Management
3. Environmental Analytics
4. Reports & Data Management
0. Exit
==========================================""")
        c = input("Choice: ").strip()
        if c == "1": collection_menu()
        elif c == "2": recycling_menu()
        elif c == "3": analytics_menu()
        elif c == "4": reports_menu()
        elif c == "0":
            save_collections()
            save_recycling()
            print("\nSession closed. Track logged, guideway clear. Roam and learn.\n")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
