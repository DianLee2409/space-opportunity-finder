"""Deterministic UCS workbook ingestion.

R1.1 / DFD 1.0: validate, clean, and seed the static satellite snapshot.
"""

from __future__ import annotations

import hashlib
import math
import sqlite3
from datetime import date, datetime
from pathlib import Path

import openpyxl
import pandas as pd


WORKBOOK = Path("data/ucs_satellites.xlsx")
DATABASE = Path("data/space.db")
SHEET_NAME = "Sheet1"
MAPPING_VERSION = "ucs_headers_v1"
AS_OF_DATE = "1 May 2023"
LICENCE = "Free and unrestricted use with attribution to Union of Concerned Scientists (UCS Satellite Database, current through 1 May 2023)."

REQUIRED_HEADERS = (
    "Launch Mass (kg.)",
    "Name of Satellite, Alternate Names",
    "NORAD Number",
    "Date of Launch",
    "Class of Orbit",
    "Type of Orbit",
    "Users",
    "Purpose",
    "Launch Vehicle",
    "Launch Site",
    "Operator/Owner",
    "Country of Operator/Owner",
    "Source Used for Orbital Data",
)


SCHEMA_SQL = """
CREATE TABLE satellites (
    satellite_id INTEGER PRIMARY KEY,
    source_row INTEGER NOT NULL UNIQUE CHECK (source_row >= 2),
    satellite_name TEXT NOT NULL CHECK (length(trim(satellite_name)) > 0),
    norad_number INTEGER CHECK (norad_number IS NULL OR norad_number > 0),
    launch_mass_kg REAL CHECK (launch_mass_kg IS NULL OR launch_mass_kg >= 0),
    class_of_orbit TEXT,
    type_of_orbit TEXT,
    users TEXT,
    purpose TEXT,
    launch_vehicle TEXT,
    launch_site TEXT,
    operator_owner TEXT,
    operator_country TEXT,
    launch_date TEXT,
    source_provenance TEXT
);
CREATE INDEX idx_satellites_mass ON satellites(launch_mass_kg);
CREATE INDEX idx_satellites_orbit ON satellites(class_of_orbit, type_of_orbit);
CREATE INDEX idx_satellites_purpose_users ON satellites(purpose, users);
CREATE INDEX idx_satellites_vehicle ON satellites(launch_vehicle);
CREATE INDEX idx_satellites_operator_country ON satellites(operator_country);
CREATE INDEX idx_satellites_launch_date ON satellites(launch_date);

CREATE TABLE dataset_meta (
    dataset_id INTEGER PRIMARY KEY CHECK (dataset_id = 1),
    source TEXT NOT NULL,
    as_of_date TEXT NOT NULL,
    licence TEXT NOT NULL,
    imported_row_count INTEGER NOT NULL CHECK (imported_row_count >= 0),
    mapping_version TEXT NOT NULL,
    source_sha256 TEXT NOT NULL
);
"""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def clean_text(value) -> str | None:
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    return text if text else None


def parse_positive_int(value) -> int | None:
    text = clean_text(value)
    if text is None:
        return None
    try:
        number = int(text)
    except (TypeError, ValueError):
        try:
            number = int(float(text))
        except (TypeError, ValueError):
            return None
    return number if number > 0 else None


def parse_mass(value) -> float | None:
    text = clean_text(value)
    if text is None:
        return None
    try:
        number = float(text.replace(",", ""))
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number >= 0 else None


def parse_launch_date(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = clean_text(value)
    if text is None:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y", "%m/%d/%Y",
                "%d-%b-%Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def header_positions(ws) -> dict[str, int]:
    positions: dict[str, int] = {}
    for column_number in range(1, ws.max_column + 1):
        header = clean_text(ws.cell(row=1, column=column_number).value)
        if header and header not in positions:
            positions[header] = column_number
    return positions


def repeated_source_positions(ws) -> list[int]:
    return [
        column_number
        for column_number in range(1, ws.max_column + 1)
        if clean_text(ws.cell(row=1, column=column_number).value) == "Source"
    ]


def ingest(workbook: Path = WORKBOOK, database: Path = DATABASE) -> dict:
    if not workbook.is_file():
        raise RuntimeError("Missing source workbook: {}".format(workbook))

    wb = openpyxl.load_workbook(workbook, read_only=True, data_only=True)
    if SHEET_NAME not in wb.sheetnames:
        wb.close()
        raise RuntimeError("Missing required worksheet: {}".format(SHEET_NAME))
    ws = wb[SHEET_NAME]
    positions = header_positions(ws)
    source_columns = repeated_source_positions(ws)

    missing_headers = [header for header in REQUIRED_HEADERS if header not in positions]
    if not source_columns:
        missing_headers.append("Source (repeated provenance columns)")
    missing_headers = list(dict.fromkeys(missing_headers))
    if missing_headers:
        wb.close()
        raise RuntimeError("Missing required header(s): {}".format(", ".join(missing_headers)))
    wb.close()

    df = pd.read_excel(workbook, sheet_name=SHEET_NAME, dtype=object)
    if len(df) < 2000:
        raise RuntimeError("Import rejected: only {} named rows; at least 2000 required".format(len(df)))

    invalid = {
        "launch_mass_kg": {"missing": 0, "invalid": 0},
        "norad_number": {"missing": 0, "invalid": 0},
        "launch_date": {"missing": 0, "invalid": 0},
    }
    rows = []
    name_column = positions["Name of Satellite, Alternate Names"]
    for frame_row, values in enumerate(df.itertuples(index=False, name=None), start=2):
        name = clean_text(values[name_column - 1])
        if name is None:
            continue

        raw_mass = values[positions["Launch Mass (kg.)"] - 1]
        mass = parse_mass(raw_mass)
        if raw_mass is None or clean_text(raw_mass) is None:
            invalid["launch_mass_kg"]["missing"] += 1
        elif mass is None:
            invalid["launch_mass_kg"]["invalid"] += 1

        raw_norad = values[positions["NORAD Number"] - 1]
        norad = parse_positive_int(raw_norad)
        if raw_norad is None or clean_text(raw_norad) is None:
            invalid["norad_number"]["missing"] += 1
        elif norad is None:
            invalid["norad_number"]["invalid"] += 1

        raw_date = values[positions["Date of Launch"] - 1]
        launch_date = parse_launch_date(raw_date)
        if raw_date is None or clean_text(raw_date) is None:
            invalid["launch_date"]["missing"] += 1
        elif launch_date is None:
            invalid["launch_date"]["invalid"] += 1

        def field(header):
            return clean_text(values[positions[header] - 1])

        provenance = []
        used_column = positions["Source Used for Orbital Data"]
        used = clean_text(values[used_column - 1])
        if used:
            provenance.append("Source Used for Orbital Data [col {}]: {}".format(used_column, used))
        for column_number in source_columns:
            source = clean_text(values[column_number - 1])
            if source:
                provenance.append("Source [col {}]: {}".format(column_number, source))

        rows.append((
            frame_row, name, norad, mass,
            field("Class of Orbit"), field("Type of Orbit"), field("Users"),
            field("Purpose"), field("Launch Vehicle"), field("Launch Site"),
            field("Operator/Owner"), field("Country of Operator/Owner"),
            launch_date, " | ".join(provenance) if provenance else None,
        ))

    if len(rows) < 2000:
        raise RuntimeError("Import rejected: only {} named rows; at least 2000 required".format(len(rows)))

    database.parent.mkdir(parents=True, exist_ok=True)
    temp_database = database.with_suffix(database.suffix + ".tmp")
    if temp_database.exists():
        temp_database.unlink()
    conn = sqlite3.connect(temp_database)
    try:
        conn.executescript(SCHEMA_SQL)
        conn.executemany(
            """
            INSERT INTO satellites (
                source_row, satellite_name, norad_number, launch_mass_kg,
                class_of_orbit, type_of_orbit, users, purpose, launch_vehicle,
                launch_site, operator_owner, operator_country, launch_date,
                source_provenance
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        source_hash = sha256_file(workbook)
        conn.execute(
            """
            INSERT INTO dataset_meta (
                dataset_id, source, as_of_date, licence, imported_row_count,
                mapping_version, source_sha256
            ) VALUES (1, ?, ?, ?, ?, ?, ?)
            """,
            (
                "UCS Satellite Database (bundled UCS Satellite Database workbook)",
                AS_OF_DATE, LICENCE, len(rows), MAPPING_VERSION, source_hash,
            ),
        )
        conn.commit()
    except Exception:
        conn.close()
        if temp_database.exists():
            temp_database.unlink()
        raise
    finally:
        if conn:
            conn.close()
    temp_database.replace(database)

    return {
        "imported_rows": len(rows),
        "invalid_or_missing": invalid,
        "sha256": sha256_file(workbook),
    }


if __name__ == "__main__":
    try:
        result = ingest()
    except (RuntimeError, sqlite3.Error, OSError) as exc:
        print("Import failed: {}".format(exc))
        raise SystemExit(1)

    print("Imported {imported_rows} satellite rows; SHA-256 {sha256}".format(**result))
    for field_name in ("launch_mass_kg", "norad_number", "launch_date"):
        counts = result["invalid_or_missing"][field_name]
        print("{}: missing={}, invalid={}".format(
            field_name, counts["missing"], counts["invalid"]
        ))
