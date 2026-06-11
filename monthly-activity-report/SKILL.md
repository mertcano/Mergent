---
name: monthly-activity-report
description: Generate a polished monthly activity report (.docx) from Azure DevOps and Trello CSV exports, automatically de-duplicating overlapping work items. Use when the user wants a monthly activity / status report built from Azure DevOps and/or Trello exports.
version: 0.1.0
author: "@SahveliKarahan"
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [reporting, azure-devops, trello, docx, automation]
    category: productivity
---

# Monthly Activity Report

Merges Azure DevOps + Trello exports and produces a client-ready monthly
activity report as a `.docx` file.

## When to Use

- The user asks for a "monthly activity report", "status report", or an
  "Azure + Trello report".
- They have an Azure DevOps work item export (CSV) and/or a Trello board
  export (CSV).

## Requirements

- Python 3.11+
- `pip install python-docx`

## Expected Input Format

**Azure DevOps CSV** columns: `ID`, `Title`, `Assigned To`, `State`,
`Iteration Path`, `Changed Date`.

**Trello CSV** columns: `Card Name`, `List`, `Members`, `Due`, `Last Activity`.

(If your column names differ, normalize the export to these headers first, or
adapt the scripts.)

## Procedure

1. **Merge** — collapse both sources into one normalized CSV. Overlapping items
   (same title in both sources) are counted once; the date comes from the
   authoritative source (default: Azure):

   ```bash
   python scripts/merge_sources.py \
     --azure azure.csv --trello trello.csv \
     --out merged.csv --authority azure
   ```

2. **Build report** — generate the `.docx` from the merged CSV:

   ```bash
   python scripts/build_docx.py \
     --in merged.csv --month "May 2026" \
     --client "Client Inc." --out report.docx
   ```

3. Return the absolute path to `report.docx` in your reply; the gateway delivers
   the file natively to the user. Append `[[as_document]]` at the end of the
   reply to preserve full quality.

## Output

The `.docx` contains: an overview, a per-project table, a per-person summary,
and a source note.

## Pitfalls

- **Missed overlaps:** Title matching relies on normalized text. The same item
  written very differently (e.g. an abbreviation vs. the full name) is not
  detected as an overlap and appears twice. When in doubt, eyeball `merged.csv`.
- **Date authority:** `--authority` decides which source's date wins. The wrong
  choice can surface a stale date in the report.
- **Client data:** Do NOT commit real exports to the repo. The samples under
  `assets/` are anonymized; keep real data local.

## Verification

`merge_sources.py` prints `Overlaps (skipped): N` and `Total unique: M` to
stderr. If those numbers match expectations, the merge is correct. Running with
the `assets/` samples yields 1 overlap and 8 unique items.
