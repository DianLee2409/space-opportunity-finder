"""Focused tests for Issues #1 through #4.

R1.1-R1.5 / DFD 1.0, 2.0 and 3.0.
"""

from pathlib import Path
import sqlite3

import pytest
import openpyxl

import ingest
from app.db import check_db_health, open_db_readonly
from app.services import (
    annual_launch_trends,
    coverage_proxy,
    get_entity_profile,
    get_filter_options,
    get_satellite_detail,
    has_commercial_token,
    opportunity_engine,
    provider_concentration,
    query_matching_records,
    query_satellites,
    validate_filters,
)


ROOT = Path(__file__).resolve().parent.parent


def test_deterministic_ingestion_row_count_and_metadata():
    summary = ingest.ingest()
    assert summary["imported_rows"] == 7560

    conn = open_db_readonly()
    try:
        assert conn.execute("SELECT COUNT(*) FROM satellites").fetchone()[0] == 7560
        meta = conn.execute("SELECT * FROM dataset_meta WHERE dataset_id = 1").fetchone()
        assert dict(meta)["as_of_date"] == "1 May 2023"
        assert dict(meta)["mapping_version"] == "ucs_headers_v1"
        assert dict(meta)["source_sha256"] == ingest.sha256_file(ROOT / "data" / "ucs_satellites.xlsx")
    finally:
        conn.close()


def test_missing_values_remain_null():
    conn = open_db_readonly()
    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM satellites "
            "WHERE launch_mass_kg IS NULL OR launch_date IS NULL"
        ).fetchone()[0]
        assert count > 0
        zero_count = conn.execute(
            "SELECT COUNT(*) FROM satellites "
            "WHERE launch_mass_kg = 0 AND source_row > 0"
        ).fetchone()[0]
        # This value is valid only if the source says 0; the test specifically
        # verifies NULLs are not used as a blanket zero-fill.
        null_mass = conn.execute(
            "SELECT COUNT(*) FROM satellites WHERE launch_mass_kg IS NULL"
        ).fetchone()[0]
        assert null_mass > 0
    finally:
        conn.close()


def test_malformed_filter_validation():
    result = validate_filters({
        "mass_min": "many",
        "mass_max": "-20",
        "page": "0",
        "per_page": "999",
        "sort": "not_a_column",
        "sort_dir": "sideways",
    })
    assert result["valid"] is False
    assert set(("mass_min", "mass_max", "page", "per_page", "sort", "sort_dir")) <= set(result["errors"])


def test_valid_default_filters():
    result = validate_filters({})
    assert result["valid"] is True
    assert result["normalized"]["mass_min"] == 50
    assert result["normalized"]["mass_max"] == 200


def test_mass_defaults_can_be_disabled_for_full_database_browsing():
    result = query_satellites(apply_default_mass=False)
    assert result["valid"] is True
    assert result["total"] == 7560
    assert result["filters"]["mass_min"] is None
    assert result["filters"]["mass_max"] is None
    assert query_satellites(page=0)["valid"] is False

    all_records = query_matching_records(apply_default_mass=False)
    assert all_records["valid"] is True
    assert all_records["total"] == 7560
    assert sum(row["launch_mass_kg"] is None for row in all_records["rows"]) == 245


def test_commercial_token_parsing():
    assert has_commercial_token("Government / Commercial / Civil")
    assert has_commercial_token("Civil,COMMERCIAL")
    assert has_commercial_token("Government; commercial")
    assert not has_commercial_token("Non-commercial")
    assert not has_commercial_token("Commercialized")


def test_r1_5_rule_calculations_and_ranking():
    records = []
    for i in range(10):
        records.append({
            "launch_mass_kg": 100,
            "class_of_orbit": "LEO",
            "type_of_orbit": "Polar",
            "purpose": "Earth Observation",
            "users": "Government / Commercial",
            "launch_vehicle": "Falcon" if i < 8 else "Launcher",
            "operator_country": "USA",
            "launch_site": "Cape",
            "launch_date": "2022-01-01",
        })
    result = opportunity_engine(records)
    assert len(result["qualified_candidates"]) == 1
    candidate = result["recommendations"][0]
    assert candidate["commercial_demand"] == 10
    assert candidate["commercial_share"] == 100.0
    assert candidate["priority_score"] >= 1
    assert candidate["provider"]["known_vehicle"] == 10
    assert candidate["provider"]["top2_share"] == 100.0
    assert candidate["provider"]["hhi"] == pytest.approx(6800.0)
    assert candidate["operator_country"]["distinct_known"] == 1
    assert candidate["launch_site"]["distinct_known"] == 1
    assert "1 May 2023" in candidate["disclaimer"]

    provider = provider_concentration(records)
    assert provider["top2_share"] == 100.0

    trends = annual_launch_trends([
        {"launch_date": "2023-05-01"},
        {"launch_date": "2023-05-02"},
        {"launch_date": None},
        {"launch_date": "not-a-date"},
    ])
    assert trends["annual_counts"] == {"2023": 1}
    assert trends["unknown_dates"] == 2


def test_coverage_proxy_excludes_noncommercial_operator_values():
    records = []
    for i in range(10):
        records.append({
            "launch_mass_kg": 100,
            "class_of_orbit": "LEO",
            "type_of_orbit": "Polar",
            "purpose": "Earth Observation",
            "users": "Commercial",
            "launch_vehicle": "Vehicle {}".format(i),
            "operator_country": "Commercial Country",
            "launch_site": "Commercial Site",
        })
    for i in range(30):
        records.append({
            "launch_mass_kg": 100,
            "class_of_orbit": "LEO",
            "type_of_orbit": "Polar",
            "purpose": "Earth Observation",
            "users": "Government",
            "launch_vehicle": "Government Vehicle {}".format(i),
            "operator_country": "Government Country {}".format(i),
            "launch_site": "Government Site {}".format(i),
        })

    result = opportunity_engine(records)
    candidate = result["qualified_candidates"][0]
    assert candidate["operator_country"]["coverage"] <= 100.0
    assert candidate["launch_site"]["coverage"] <= 100.0
    assert candidate["operator_country"]["distinct_known"] == 1
    assert candidate["launch_site"]["distinct_known"] == 1
    assert coverage_proxy(records, "operator_country")["known_values"] == 10


def test_opportunity_engine_rationale_and_coverage_summary():
    records = []
    for i in range(10):
        records.append({
            "launch_mass_kg": 100,
            "class_of_orbit": "LEO",
            "type_of_orbit": "Polar",
            "purpose": "Earth Observation",
            "users": "Commercial",
            "launch_vehicle": "Vehicle {}".format(i),
            "operator_country": "Country {}".format(i),
            "launch_site": "Site {}".format(i),
        })
    records.extend([
        {"launch_mass_kg": None},
        {"launch_mass_kg": 250},
        {"launch_mass_kg": 100, "class_of_orbit": None, "type_of_orbit": "Polar",
         "purpose": "Earth Observation"},
    ])
    result = opportunity_engine(records)
    assert "Demand-evidence-only" in result["qualified_candidates"][0]["rationale"]
    assert result["recommendations"] == []
    assert result["coverage_summary"] == {
        "input_rows": 13,
        "excluded_unknown_mass": 1,
        "outside_mass_range": 1,
        "excluded_unknown_orbit_or_purpose": 1,
    }


def test_ui_read_helpers_are_read_only_and_return_records():
    options = get_filter_options()
    assert "users" in options
    detail = get_satellite_detail(1)
    assert detail["satellite_id"] == 1
    assert get_satellite_detail(-1) is None

    profile = get_entity_profile("launch_vehicle", detail["launch_vehicle"])
    assert profile["total"] > 0
    assert all(row["launch_vehicle"] == detail["launch_vehicle"] for row in profile["records"])
    with pytest.raises(ValueError):
        get_entity_profile("unsupported", "example")


def test_database_readonly_enforcement():
    health = check_db_health()
    assert health["ok"] is True
    assert health["row_count"] == 7560

    conn = open_db_readonly()
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("INSERT INTO satellites (source_row, satellite_name) VALUES (9999999, 'X')")
    finally:
        conn.close()


def test_ingest_rejects_workbook_missing_required_header(tmp_path):
    workbook_path = tmp_path / "missing_header.xlsx"
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = ingest.SHEET_NAME
    worksheet.append(["Name of Satellite, Alternate Names"])
    workbook.save(workbook_path)

    with pytest.raises(RuntimeError, match="Missing required header"):
        ingest.ingest(workbook=workbook_path, database=tmp_path / "unused.db")


def test_database_health_rejects_fewer_than_2000_satellite_rows(tmp_path):
    database_path = tmp_path / "small.db"
    conn = sqlite3.connect(database_path)
    try:
        conn.executescript(ingest.SCHEMA_SQL)
        conn.execute(
            """
            INSERT INTO dataset_meta (
                dataset_id, source, as_of_date, licence, imported_row_count,
                mapping_version, source_sha256
            ) VALUES (1, 'test', '1 May 2023', 'test', 2, 'test', 'test')
            """
        )
        conn.executemany(
            "INSERT INTO satellites (source_row, satellite_name) VALUES (?, ?)",
            [(2, "Satellite A"), (3, "Satellite B")],
        )
        conn.commit()
    finally:
        conn.close()

    health = check_db_health(database_path)
    assert health["ok"] is False
    assert health["row_count"] == 2
    assert any("at least 2000 required" in error for error in health["errors"])

    conn = sqlite3.connect(database_path)
    try:
        conn.execute("DELETE FROM dataset_meta")
        conn.commit()
    finally:
        conn.close()
    health = check_db_health(database_path)
    assert health["ok"] is False
    assert any("exactly 1 required" in error for error in health["errors"])
