#!/usr/bin/env python3
"""
Merge Azure DevOps + Trello exports into a single normalized CSV.

Overlap rule:
  If the same work item exists in both sources (titles are normalized and
  matched), the DATE is taken from the authoritative source. Default
  authority: Azure (override with --authority). This prevents the same
  item from being reported twice.

Usage:
  python merge_sources.py --azure azure.csv --trello trello.csv --out merged.csv
  python merge_sources.py --azure azure.csv --trello trello.csv --out merged.csv --authority trello
"""
import argparse
import csv
import re
import sys

# Trello list -> normalized status (Azure-state style)
STATUS_MAP = {
    "done": "Done",
    "in progress": "In Progress",
    "to do": "To Do", "todo": "To Do",
    "new": "New",
}


def normalize_title(s: str) -> str:
    """For matching: lowercase, strip punctuation and extra whitespace."""
    s = (s or "").lower().strip()
    s = re.sub(r"[^a-z0-9\s]", "", s)
    s = re.sub(r"\s+", " ", s)
    return s


def normalize_status(s: str) -> str:
    return STATUS_MAP.get((s or "").lower().strip(), (s or "").strip() or "Unknown")


def read_azure(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "source": "Azure",
                "title": (r.get("Title") or "").strip(),
                "assignee": (r.get("Assigned To") or "").strip(),
                "status": normalize_status(r.get("State")),
                "date": (r.get("Changed Date") or "").strip(),
                "project": (r.get("Iteration Path") or "").split("\\")[0].strip(),
            })
    return rows


def read_trello(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "source": "Trello",
                "title": (r.get("Card Name") or "").strip(),
                "assignee": (r.get("Members") or "").strip(),
                "status": normalize_status(r.get("List")),
                "date": (r.get("Last Activity") or "").strip(),
                "project": "",
            })
    return rows


def merge(azure_rows, trello_rows, authority):
    """Authoritative source goes first; overlapping items are skipped."""
    if authority == "trello":
        primary, secondary = trello_rows, azure_rows
    else:
        primary, secondary = azure_rows, trello_rows

    result = list(primary)
    seen = {normalize_title(r["title"]) for r in primary}
    overlaps = 0
    for r in secondary:
        k = normalize_title(r["title"])
        if k in seen:
            overlaps += 1
            continue
        result.append(r)
        seen.add(k)
    return result, overlaps


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--azure", required=True)
    p.add_argument("--trello", required=True)
    p.add_argument("--out", default="merged.csv")
    p.add_argument("--authority", choices=["azure", "trello"], default="azure",
                   help="Which source wins the date on overlap (default: azure)")
    a = p.parse_args()

    az = read_azure(a.azure)
    tr = read_trello(a.trello)
    result, overlaps = merge(az, tr, a.authority)

    fields = ["source", "title", "assignee", "status", "date", "project"]
    with open(a.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(result)

    print(f"Azure: {len(az)} | Trello: {len(tr)} | Overlaps (skipped): {overlaps} "
          f"| Total unique: {len(result)} -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
