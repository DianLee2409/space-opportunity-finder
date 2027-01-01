"""SQLite data-tier helpers.

R1.1 / DFD 1.0, R1.1-US1/US2 and Issue #6: health-checked read-only access.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional, Union


WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = WORKSPACE_ROOT / "data" / "space.db"


def open_db_readonly(db_path: Optional[Union[str, Path]] = None) -> sqlite3.Connection:
    """Open the local database in SQLite URI read-only mode."""
    path = Path(db_path) if db_path is not None else DB_PATH
    path = path.resolve()
    if not path.is_file():
        raise sqlite3.OperationalError("Database is unavailable: {}".format(path))

    uri = f"{path.as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def open_db(db_path: Optional[Union[str, Path]] = None) -> sqlite3.Connection:
    """Alias for open_db_readonly(), kept for clear call-site intent."""
    return open_db_readonly(db_path)


def check_db_health(db_path: Optional[Union[str, Path]] = None) -> dict:
    """Verify required tables, the audited schema, and the minimum row count."""
    required_tables = {"satellites", "dataset_meta"}
    required_satellite_columns = {
        "satellite_id", "source_row", "satellite_name", "norad_number",
        "launch_mass_kg", "class_of_orbit", "type_of_orbit", "users",
        "purpose", "launch_vehicle", "launch_site", "operator_owner",
        "operator_country", "launch_date", "source_provenance",
    }
    required_meta_columns = {
        "dataset_id", "source", "as_of_date", "licence",
        "imported_row_count", "mapping_version", "source_sha256",
    }
    errors = []
    row_count = 0

    try:
        conn = open_db_readonly(db_path)
        try:
            tables = {
                row[0] for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )
            }
            missing_tables = sorted(required_tables - tables)
            if missing_tables:
                errors.append("Missing required tables: {}".format(", ".join(missing_tables)))

            if "satellites" in tables:
                satellite_columns = {
                    row[1] for row in conn.execute("PRAGMA table_info(satellites)")
                }
                missing = sorted(required_satellite_columns - satellite_columns)
                if missing:
                    errors.append("Missing satellite columns: {}".format(", ".join(missing)))
                row_count = conn.execute("SELECT COUNT(*) FROM satellites").fetchone()[0]
                if row_count < 2000:
                    errors.append("satellites has {} rows; at least 2000 required".format(row_count))

            if "dataset_meta" in tables:
                meta_columns = {
                    row[1] for row in conn.execute("PRAGMA table_info(dataset_meta)")
                }
                missing = sorted(required_meta_columns - meta_columns)
                if missing:
                    errors.append("Missing dataset_meta columns: {}".format(", ".join(missing)))
                meta_count = conn.execute("SELECT COUNT(*) FROM dataset_meta").fetchone()[0]
                if meta_count != 1:
                    errors.append(
                        "dataset_meta has {} rows; exactly 1 required".format(meta_count)
                    )
        finally:
            conn.close()
    except (sqlite3.Error, OSError) as exc:
        errors.append(str(exc))

    return {"ok": not errors, "row_count": row_count, "errors": errors}
