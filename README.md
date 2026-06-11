# Mergent

**A [Hermes Agent](https://github.com/NousResearch/hermes-agent) skill that merges
Azure DevOps + Trello exports into one de-duplicated monthly activity report
(`.docx`).**

Teams often track the same work in two tools — Azure DevOps (work items) and
Trello (cards). Come reporting time, the same task shows up twice. Mergent fixes
that.

## What it does

1. **Merge** — `merge_sources.py` collapses both CSV exports into one normalized
   list. Items present in both sources are matched by normalized title and
   counted **once**; the date is taken from an authoritative source
   (configurable, default: Azure).
2. **Report** — `build_docx.py` renders a Word document: an overview,
   per-project tables, a per-person summary, and a transparency note about the
   merge.

When invoked as a Hermes skill (`/monthly-activity-report`), the agent runs both
steps automatically.

## Install

```bash
hermes skills tap add mertcano/mergent
hermes skills install mertcano/mergent/monthly-activity-report
```

Or install the single skill directly, without adding the tap:

```bash
hermes skills install mertcano/mergent/skills/monthly-activity-report
```

## Usage

In any Hermes surface (CLI, Telegram, Discord, …):

```
/monthly-activity-report build a report for May 2026 from my Azure and Trello exports
```

Or run the scripts standalone — no Hermes required:

```bash
pip install python-docx
python skills/monthly-activity-report/scripts/merge_sources.py \
  --azure azure.csv --trello trello.csv --out merged.csv
python skills/monthly-activity-report/scripts/build_docx.py \
  --in merged.csv --month "May 2026" --client "Client Inc." --out report.docx
```

## Expected input

**Azure DevOps CSV:** `ID`, `Title`, `Assigned To`, `State`, `Iteration Path`,
`Changed Date`.

**Trello CSV:** `Card Name`, `List`, `Members`, `Due`, `Last Activity`.

Anonymized samples live under `skills/monthly-activity-report/assets/`. Running
with them yields **1 overlap skipped** and **8 unique items**.

## Notes

- Real client exports are **not** committed — keep them local.
- `--authority {azure,trello}` controls which source wins the date on overlap.
- Only external dependency: `python-docx`.

## License

MIT
