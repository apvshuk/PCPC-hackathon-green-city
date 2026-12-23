"""
==========================================================
 GREENCITY — Waste Management & Recycling Monitoring System
 UE26CS151A - Hackathon Level 3, Problem Statement 7
 Apoorva Kumar Shukla | PES University, CSE(AIML)
==========================================================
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
LOW_RECYCLING_THRESHOLD = 40.0

collection_records = []
recycling_logs = []


# ---------------------------------------------------------------
# UTILITIES
# ---------------------------------------------------------------
def banner():
    print("=" * 62)
    print("   G R E E N C I T Y  —  Civic Waste & Recycling Console")
    print("   Guideway Division | prototyped en route to IMER")
    print("=" * 62)


def rail_gauge(label, pct, width=24):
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


if __name__ == "__main__":
    banner()
    print("Core utilities ready. Features coming next.")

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
