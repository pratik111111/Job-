#!/usr/bin/env python3
"""Rank reviewed job postings and export a private application log."""
import argparse
import json
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

BATCH_SIZE = 20
STATUSES = {"ready", "needs review", "submitted", "interview scheduled", "closed", "skipped"}
COLUMNS = (
    "company", "title", "location", "posted_date", "source_url", "apply_url",
    "fit", "status", "submitted_at", "confirmation", "interview_at", "notes",
)


def parse_timestamp(value):
    timestamp = datetime.fromisoformat(value)
    if timestamp.utcoffset() is None:
        raise ValueError("timestamps must include a time zone")
    return timestamp


def load_jobs(path):
    jobs = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(jobs, list):
        raise ValueError("expected a JSON array")
    seen = set()
    for index, row in enumerate(jobs, 1):
        try:
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            if any(not isinstance(row.get(key, ""), str) for key in COLUMNS if key != "fit"):
                raise ValueError("text fields must be strings")
            for key in ("company", "title", "source_url", "apply_url"):
                if not row.get(key, "").strip():
                    raise ValueError(f"{key} is required")
            for key in ("source_url", "apply_url"):
                url = urlsplit(row[key])
                if url.scheme not in {"http", "https"} or not url.hostname:
                    raise ValueError(f"{key} must be an HTTP(S) URL")
            if row.get("posted_date"):
                posted = date.fromisoformat(row["posted_date"])
                if posted.isoformat() != row["posted_date"]:
                    raise ValueError("posted_date must use YYYY-MM-DD")
            if type(row.get("fit")) is not int or not 0 <= row["fit"] <= 100:
                raise ValueError("fit must be an integer from 0 to 100")
            if row.get("status") not in STATUSES:
                raise ValueError("invalid status")
            if bool(row.get("submitted_at")) != bool(row.get("confirmation", "").strip()):
                raise ValueError("submission timestamp and confirmation must be recorded together")
            if row.get("submitted_at"):
                parse_timestamp(row["submitted_at"])
            if row["status"] in {"submitted", "interview scheduled"} and not row.get("submitted_at"):
                raise ValueError("submitted applications need a timestamp and confirmation")
            if row["status"] == "interview scheduled":
                parse_timestamp(row.get("interview_at", ""))
            key = row.get("job_key", row["apply_url"]).strip().casefold()
            if not key or key in seen:
                raise ValueError("duplicate or empty job_key")
            seen.add(key)
        except (ValueError, TypeError, AttributeError) as error:
            raise ValueError(f"row {index}: {error}") from error
    return jobs


def queue(jobs):
    ready = [row for row in jobs if row["status"] == "ready" and not row.get("submitted_at")]
    return sorted(ready, key=lambda row: (row.get("posted_date", ""), row["fit"]), reverse=True)[:BATCH_SIZE]


def export(jobs, output):
    from openpyxl import Workbook
    from openpyxl.utils import get_column_letter

    workbook = Workbook()
    workbook.remove(workbook.active)
    submitted = sorted(
        (row for row in jobs if row.get("submitted_at")),
        key=lambda row: parse_timestamp(row["submitted_at"]),
        reverse=True,
    )
    for name, rows in (("Submitted", submitted), ("Next 20", queue(jobs)), ("All jobs", jobs)):
        sheet = workbook.create_sheet(name)
        sheet.append([key.replace("_", " ").title() for key in COLUMNS])
        for row in rows:
            sheet.append([row.get(key, "") for key in COLUMNS])
            for cell in sheet[sheet.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        for index, key in enumerate(COLUMNS, 1):
            sheet.column_dimensions[get_column_letter(index)].width = (
                45 if key.endswith("url") or key in {"confirmation", "notes"} else 25
            )
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
    workbook.save(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", type=Path)
    parser.add_argument("--output", type=Path, default=Path("applications.xlsx"))
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".xlsx":
            raise ValueError("output path must end in .xlsx")
        jobs = load_jobs(args.jobs)
        export(jobs, args.output)
    except (ValueError, OSError, ImportError) as error:
        parser.exit(1, f"Lisa: {error}\n")
    print(f"Exported {sum(bool(row.get('submitted_at')) for row in jobs)} confirmed applications "
          f"and {len(queue(jobs))} ready jobs to {args.output}")


if __name__ == "__main__":
    main()
