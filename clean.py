"""Clean a prospect list: one row per firm, plus a list of rows to check.

Usage: python3 clean.py sample-prospects.csv

Writes clean.csv and review.csv beside the input file, replacing any
earlier versions. The input file is only ever read.
"""

import csv
import re
import sys
from datetime import date
from pathlib import Path

NEEDED_COLUMNS = ("week", "firm", "email", "website")
OUTPUT_NAMES = ("clean.csv", "review.csv")


def normalise_website(website):
    """Drop capitals, http(s)://, www. and trailing slashes."""
    website = website.strip().lower()
    website = re.sub(r"^https?://", "", website)
    website = re.sub(r"^www\.", "", website)
    return website.rstrip("/")


def review_reason(row):
    """Say why a person must check this row, or return "" if it is fine."""
    reasons = []
    email = row["email"].strip().lower()
    website = normalise_website(row["website"])
    website_domain = re.split(r"[/?#:]", website)[0]

    if not website:
        reasons.append("website missing")
    if not email:
        reasons.append("email missing")
    elif website:
        email_domain = email.rpartition("@")[2]
        if email_domain != website_domain:
            reasons.append(
                f"email domain ({email_domain}) differs from website ({website_domain})"
            )
    return "; ".join(reasons)


def read_rows(path):
    """Return (columns, rows), or raise ValueError if the file is unusable."""
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        missing = [name for name in NEEDED_COLUMNS if name not in columns]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")

        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"line {reader.line_num}: wrong number of columns")
            try:
                date.fromisoformat(row["week"].strip())
            except ValueError:
                raise ValueError(
                    f"line {reader.line_num}: week {row['week']!r} is not a YYYY-MM-DD date"
                ) from None
            rows.append(row)
    return columns, rows


def latest_per_firm(rows):
    """Keep each firm's latest row, in the order firms first appear."""
    firms = {}
    for number, row in enumerate(rows):
        # Rows with no website can't be matched, so each gets its own key.
        key = normalise_website(row["website"]) or number
        kept = firms.get(key)
        if kept is None or week_of(row) >= week_of(kept):
            firms[key] = row
    return list(firms.values())


def week_of(row):
    return date.fromisoformat(row["week"].strip())


def write_rows(path, columns, rows):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def clean(input_path):
    """Write both output files and return the one-line summary."""
    input_path = Path(input_path)
    outputs = [input_path.parent / name for name in OUTPUT_NAMES]
    if input_path.name.lower() in OUTPUT_NAMES or any(
        output.exists() and output.samefile(input_path) for output in outputs
    ):
        raise ValueError("this would overwrite the input file; rename it first")

    columns, rows = read_rows(input_path)
    firms = latest_per_firm(rows)
    review = []
    for row in firms:
        reason = review_reason(row)
        if reason:
            review.append({**row, "reason": reason})

    write_rows(outputs[0], columns, firms)
    write_rows(outputs[1], [*columns, "reason"], review)
    return f"{len(rows)} rows in, {len(firms)} firms out, {len(review)} firms to review"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 clean.py your-list.csv")
    try:
        print(clean(sys.argv[1]))
    except UnicodeDecodeError:
        sys.exit("Error: the file is not UTF-8; save it again as 'CSV UTF-8'")
    except (OSError, ValueError, csv.Error) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
