#!/usr/bin/env python3
"""
Generate an English monthly activity report (.docx) from the merged CSV.

Usage:
  python build_docx.py --in merged.csv --month "May 2026" --out report.docx
  python build_docx.py --in merged.csv --month "May 2026" --client "Acme Inc." --out report.docx
"""
import argparse
import csv
from collections import defaultdict

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def heading(doc, text, size, bold=True, color=None, align=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor(*color)
    if align is not None:
        p.alignment = align
    return p


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="src", required=True)
    p.add_argument("--month", required=True, help='e.g. "May 2026"')
    p.add_argument("--client", default="")
    p.add_argument("--out", default="report.docx")
    a = p.parse_args()

    rows = read(a.src)
    doc = Document()

    # Cover / title
    heading(doc, "MONTHLY ACTIVITY REPORT", 20, color=(0x1F, 0x3A, 0x5F),
            align=WD_ALIGN_PARAGRAPH.CENTER)
    if a.client:
        heading(doc, a.client, 13, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    heading(doc, a.month, 13, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph()

    # Summary
    total = len(rows)
    done = sum(1 for r in rows if r["status"] == "Done")
    ongoing = sum(1 for r in rows if r["status"] == "In Progress")
    heading(doc, "1. Overview", 14)
    doc.add_paragraph(
        f"A total of {total} work items were handled this period. "
        f"{done} items were completed and {ongoing} are still in progress."
    )

    # By project (Azure has project; Trello is blank -> "General")
    heading(doc, "2. Breakdown by Project", 14)
    by_project = defaultdict(list)
    for r in rows:
        by_project[r["project"] or "General"].append(r)
    for project, items in sorted(by_project.items()):
        heading(doc, project, 12, color=(0x2C, 0x5F, 0x8A))
        tab = doc.add_table(rows=1, cols=4)
        tab.style = "Light Grid Accent 1"
        hdr = tab.rows[0].cells
        hdr[0].text, hdr[1].text, hdr[2].text, hdr[3].text = "Item", "Owner", "Status", "Date"
        for r in items:
            c = tab.add_row().cells
            c[0].text = r["title"]
            c[1].text = r["assignee"]
            c[2].text = r["status"]
            c[3].text = r["date"]
        doc.add_paragraph()

    # By person
    heading(doc, "3. Breakdown by Person", 14)
    by_person = defaultdict(int)
    for r in rows:
        by_person[r["assignee"] or "Unassigned"] += 1
    for person, count in sorted(by_person.items(), key=lambda x: -x[1]):
        doc.add_paragraph(f"{person}: {count} items", style="List Bullet")

    # Source note (transparency)
    doc.add_paragraph()
    note = doc.add_paragraph()
    nr = note.add_run(
        "Note: Data is merged from Azure DevOps and Trello exports; "
        "overlapping records are counted once."
    )
    nr.italic = True
    nr.font.size = Pt(9)

    doc.save(a.out)
    print(f"Report created: {a.out} ({total} items)")


if __name__ == "__main__":
    main()
