"""
Day 28: turn report rows into a CSV file that the browser downloads.

The file is made in memory. We never send a file from our data folder,
so nobody can download users.json or products.json.
"""

import csv
from io import StringIO

from flask import Response


def safe_text(value):
    """
    A spreadsheet can run text that starts with = + - or @ as a formula.
    A single quote in front makes it plain text again. Numbers do not change.
    """

    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value

    return value


def csv_download(rows: list, columns: list, filename: str) -> Response:
    """
    Return a response that the browser saves as a CSV file.
    """

    # StringIO works like an open file, but it is only in memory.
    file = StringIO(newline="")

    # The same DictWriter as on Day 11.
    writer = csv.DictWriter(file, fieldnames=columns)
    writer.writeheader()

    for row in rows:
        writer.writerow({column: safe_text(row[column]) for column in columns})

    # utf-8-sig helps Excel to show all letters correctly.
    return Response(
        file.getvalue().encode("utf-8-sig"),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
