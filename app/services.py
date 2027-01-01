"""Logic-tier validation, queries, aggregations, and R1.5 recommendations.

R1.2-R1.5 / DFD 2.0 and 3.0.
"""

from __future__ import annotations

import math
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable, Mapping

from .db import open_db_readonly


SORTABLE_COLUMNS = {
    "satellite_name": "satellite_name",
    "launch_mass_kg": "launch_mass_kg",
    "launch_date": "launch_date",
    "operator_country": "operator_country",
    "launch_site": "launch_site",
    "operator_owner": "operator_owner",
    "launch_vehicle": "launch_vehicle",
    "norad_number": "norad_number",
}

CATEGORICAL_FILTERS = (
    "class_of_orbit", "type_of_orbit", "users", "purpose",
    "launch_vehicle", "launch_site", "operator_owner", "operator_country",
)
TEXT_FILTERS = ("satellite_name", "launch_date", "source_provenance")
FILTER_FIELDS = (
    "mass_min", "mass_max", "norad_number", *TEXT_FILTERS, *CATEGORICAL_FILTERS,
)

AS_OF_DATE = "1 May 2023"
DISCLAIMER = (
    "This recommendation describes observed UCS-record patterns, not verified unmet demand "
    "or a financial forecast. The snapshot is as of 1 May 2023. UCS does not measure direct "
    "launch cost, customer intent, current launch capacity, team coverage, post-snapshot "
    "activity, revenue, profitability, or investment return."
)

DEFAULT_R1_5_THRESHOLDS = {
    "mass_min": 50,
    "mass_max": 200,
    "minimum_commercial_demand": 5,
    "minimum_commercial_share": 20.0,
    "minimum_provider_records": 5,
    "top2_share": 60.0,
    "hhi": 2500.0,
    "minimum_coverage_records": 5,
    "minimum_known_coverage": 80.0,
    "maximum_distinct_narrow_values": 2,
}


def clean_optional_text(value) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def validate_filters(
    params: Mapping | None = None,
    apply_default_mass: bool = True,
) -> dict:
    """Normalize filter input and return friendly field errors."""
    source = dict(params or {})
    normalized = {
        "mass_min": DEFAULT_R1_5_THRESHOLDS["mass_min"] if apply_default_mass else None,
        "mass_max": DEFAULT_R1_5_THRESHOLDS["mass_max"] if apply_default_mass else None,
        "page": 1,
        "per_page": 50,
        "sort": "satellite_name",
        "sort_dir": "asc",
    }
    for field in CATEGORICAL_FILTERS:
        normalized[field] = clean_optional_text(source.get(field))
    for field in TEXT_FILTERS:
        normalized[field] = clean_optional_text(source.get(field))
    errors = {}

    for field in ("mass_min", "mass_max"):
        if field in source and source.get(field) not in (None, ""):
            raw = str(source.get(field)).strip()
            try:
                number = float(raw)
                if not math.isfinite(number) or number < 0:
                    raise ValueError
            except (TypeError, ValueError):
                errors[field] = "Enter a non-negative number for {}.".format(field.replace("_", " "))
            else:
                normalized[field] = number

    if "norad_number" in source and source.get("norad_number") not in (None, ""):
        raw_norad = str(source.get("norad_number")).strip()
        try:
            norad_number = int(raw_norad)
            if norad_number < 1 or str(norad_number) != raw_norad:
                raise ValueError
        except (TypeError, ValueError):
            errors["norad_number"] = "Enter a positive whole NORAD number."
        else:
            normalized["norad_number"] = norad_number
    else:
        normalized["norad_number"] = None

    if (
        normalized["mass_min"] is not None
        and normalized["mass_max"] is not None
        and normalized["mass_min"] > normalized["mass_max"]
    ):
        errors["mass_range"] = "Lower mass bound must be less than or equal to upper mass bound."

    for field in ("page", "per_page"):
        if field in source and source.get(field) not in (None, ""):
            raw = str(source.get(field)).strip()
            try:
                number = int(raw)
                if str(number) != raw and not raw.isdigit():
                    raise ValueError
            except (TypeError, ValueError):
                errors[field] = "Enter a whole number for {}.".format(field)
            else:
                normalized[field] = number
    if normalized["page"] < 1:
        errors["page"] = "Page must be at least 1."
    if normalized["per_page"] < 1 or normalized["per_page"] > 200:
        errors["per_page"] = "Page size must be between 1 and 200."

    sort = clean_optional_text(source.get("sort"))
    if sort is not None:
        if sort not in SORTABLE_COLUMNS:
            errors["sort"] = "Choose a supported sortable field."
        else:
            normalized["sort"] = sort
    sort_dir = clean_optional_text(source.get("sort_dir"))
    if sort_dir is not None:
        sort_dir = sort_dir.lower()
        if sort_dir not in ("asc", "desc"):
            errors["sort_dir"] = "Sort direction must be asc or desc."
        else:
            normalized["sort_dir"] = sort_dir

    return {"valid": not errors, "normalized": normalized, "errors": errors}


def commercial_tokens(value) -> list[str]:
    if value is None:
        return []
    return [token.strip() for token in re.split(r"[/,;]", str(value)) if token.strip()]


def is_commercial(value) -> bool:
    return any(token.casefold() == "commercial" for token in commercial_tokens(value))


def has_commercial_token(value) -> bool:
    """Exact-token commercial check; does not match Non-commercial."""
    return is_commercial(value)


def _row_value(row, key):
    if isinstance(row, Mapping):
        return row.get(key)
    if isinstance(row, sqlite3.Row):
        return row[key]
    return getattr(row, key, None)


def _where_clauses(filters: Mapping) -> tuple[str, list]:
    """Build parameterized predicates for audited fields (R2-US1 / DFD 2.0)."""
    clauses = []
    params = []
    if filters["mass_min"] is not None:
        clauses.append("launch_mass_kg >= ?")
        params.append(filters["mass_min"])
    if filters["mass_max"] is not None:
        clauses.append("launch_mass_kg <= ?")
        params.append(filters["mass_max"])
    if filters["norad_number"] is not None:
        clauses.append("norad_number = ?")
        params.append(filters["norad_number"])
    for field in TEXT_FILTERS:
        value = clean_optional_text(filters.get(field))
        if value is not None:
            escaped = value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            clauses.append("{} LIKE ? ESCAPE '\\'".format(field))
            params.append("%{}%".format(escaped))
    for field in CATEGORICAL_FILTERS:
        value = clean_optional_text(filters.get(field))
        if value is not None:
            clauses.append("{} = ?".format(field))
            params.append(value)
    return (" AND ".join(clauses) if clauses else "1 = 1"), params


def query_satellites(
    filters: Mapping | None = None,
    db_path: str | Path | None = None,
    page: int | None = None,
    per_page: int | None = None,
    sort: str | None = None,
    sort_dir: str | None = None,
    apply_default_mass: bool = True,
) -> dict:
    """Run a parameterized AND-filtered query and return a paginated result."""
    params = dict(filters or {})
    for field, value in (
        ("page", page), ("per_page", per_page), ("sort", sort), ("sort_dir", sort_dir)
    ):
        if value is not None:
            params[field] = value
    validation = validate_filters(params, apply_default_mass=apply_default_mass)
    if not validation["valid"]:
        return {"valid": False, "errors": validation["errors"], "rows": [], "total": 0}
    f = validation["normalized"]
    where_sql, query_params = _where_clauses(f)
    conn = open_db_readonly(db_path)
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM satellites WHERE {}".format(where_sql), query_params
        ).fetchone()[0]
        order_column = SORTABLE_COLUMNS[f["sort"]]
        direction = "ASC" if f["sort_dir"] == "asc" else "DESC"
        offset = (f["page"] - 1) * f["per_page"]
        rows = conn.execute(
            "SELECT * FROM satellites WHERE {} "
            "ORDER BY {} {} LIMIT ? OFFSET ?".format(where_sql, order_column, direction),
            query_params + [f["per_page"], offset],
        ).fetchall()
        rows = [dict(row) for row in rows]
    finally:
        conn.close()

    return {
        "valid": True,
        "errors": {},
        "rows": rows,
        "total": total,
        "page": f["page"],
        "per_page": f["per_page"],
        "total_pages": (total + f["per_page"] - 1) // f["per_page"],
        "filters": f,
    }


def query_matching_records(
    filters: Mapping | None = None,
    apply_default_mass: bool = True,
    db_path: str | Path | None = None,
) -> dict:
    """Return all records matching filters, without pagination."""
    validation = validate_filters(filters, apply_default_mass=apply_default_mass)
    if not validation["valid"]:
        return {"valid": False, "errors": validation["errors"], "rows": [], "total": 0}
    f = validation["normalized"]
    where_sql, params = _where_clauses(f)

    conn = open_db_readonly(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM satellites WHERE {}".format(where_sql), params
        ).fetchall()
        rows = [dict(row) for row in rows]
    finally:
        conn.close()
    return {
        "valid": True,
        "errors": {},
        "rows": rows,
        "total": len(rows),
        "filters": f,
    }


def get_filter_options(db_path: str | Path | None = None) -> dict:
    """Return sorted, known values for each categorical satellite filter."""
    options = {}
    conn = open_db_readonly(db_path)
    try:
        for field in CATEGORICAL_FILTERS:
            options[field] = [
                row[0] for row in conn.execute(
                    "SELECT DISTINCT {} FROM satellites "
                    "WHERE {} IS NOT NULL AND trim({}) != '' "
                    "ORDER BY {} COLLATE NOCASE".format(field, field, field, field)
                )
            ]
    finally:
        conn.close()
    return options


def get_satellite_detail(
    satellite_id: int,
    db_path: str | Path | None = None,
) -> dict | None:
    """Return one satellite row, including source provenance, or None."""
    conn = open_db_readonly(db_path)
    try:
        row = conn.execute(
            "SELECT * FROM satellites WHERE satellite_id = ?", (satellite_id,)
        ).fetchone()
        return dict(row) if row is not None else None
    finally:
        conn.close()


def get_entity_profile(
    entity_type: str,
    entity_name: str,
    db_path: str | Path | None = None,
) -> dict:
    """Return an entity's matching satellite records for supported profile types."""
    fields = {"launch_vehicle": "launch_vehicle", "operator_owner": "operator_owner"}
    if entity_type not in fields:
        raise ValueError("Unsupported entity type: {}".format(entity_type))
    conn = open_db_readonly(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM satellites WHERE {} = ? ORDER BY satellite_name COLLATE NOCASE".format(
                fields[entity_type]
            ),
            (entity_name,),
        ).fetchall()
        records = [dict(row) for row in rows]
    finally:
        conn.close()
    return {
        "entity_type": entity_type,
        "entity_name": entity_name,
        "total": len(records),
        "records": records,
    }


def known_value_summary(rows: Iterable, field: str) -> dict:
    values = []
    unknown = 0
    for row in rows:
        value = clean_optional_text(_row_value(row, field))
        if value is None:
            unknown += 1
        else:
            values.append(value)
    counts = Counter(values)
    return {
        "counts": dict(counts),
        "ranked": sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold())),
        "known": sum(counts.values()),
        "unknown": unknown,
        "total": unknown + sum(counts.values()),
    }


def commercial_share(records: Iterable) -> dict:
    records = list(records)
    known = [row for row in records if clean_optional_text(_row_value(row, "users")) is not None]
    commercial = sum(1 for row in known if is_commercial(_row_value(row, "users")))
    share = (commercial / len(known) * 100.0) if known else None
    return {
        "commercial_volume": commercial,
        "known_users": len(known),
        "unknown_users": len(records) - len(known),
        "commercial_share": share,
    }


def provider_concentration(records: Iterable) -> dict:
    records = list(records)
    commercial = [row for row in records if is_commercial(_row_value(row, "users"))]
    known_vehicle = [
        value for value in (
            clean_optional_text(_row_value(row, "launch_vehicle"))
            for row in commercial
        )
        if value is not None
    ]
    unknown = len(commercial) - len(known_vehicle)
    counts = Counter(known_vehicle)
    if not known_vehicle:
        return {
            "known_vehicle": 0, "unknown_vehicle": unknown,
            "top2_share": None, "hhi": None, "vehicle_counts": {},
        }
    ranked = sorted(counts.values(), reverse=True)
    top2 = sum(ranked[:2]) / len(known_vehicle) * 100.0
    hhi = 10000.0 * sum((count / len(known_vehicle)) ** 2 for count in counts.values())
    return {
        "known_vehicle": len(known_vehicle),
        "unknown_vehicle": unknown,
        "top2_share": top2,
        "hhi": hhi,
        "vehicle_counts": dict(counts),
    }


def annual_launch_trends(records: Iterable, cutoff: str = "2023-05-01") -> dict:
    records = list(records)
    counts = Counter()
    unknown = 0
    for row in records:
        launch_date = clean_optional_text(_row_value(row, "launch_date"))
        if launch_date is None:
            unknown += 1
            continue
        try:
            year = launch_date[:4]
            int(year)
            if launch_date > cutoff:
                continue
            counts[year] += 1
        except (ValueError, TypeError):
            unknown += 1
    return {"annual_counts": dict(sorted(counts.items())), "unknown_dates": unknown}


def coverage_proxy(records: Iterable, field: str) -> dict:
    records = list(records)
    commercial_rows = [
        row for row in records if is_commercial(_row_value(row, "users"))
    ]
    summary = known_value_summary(commercial_rows, field)
    commercial_volume = len(commercial_rows)
    coverage = summary["known"] / commercial_volume * 100.0 if commercial_volume else None
    return {
        "distinct_known": len(summary["counts"]),
        "known_values": summary["known"],
        "unknown_values": summary["unknown"],
        "commercial_volume": commercial_volume,
        "coverage": coverage,
    }


def mass_range_label(mass_min, mass_max) -> str:
    def label(value):
        return str(int(value)) if float(value).is_integer() else str(value)
    return "{}-{} kg".format(label(mass_min), label(mass_max))


def opportunity_engine(records: Iterable, thresholds: Mapping | None = None) -> dict:
    """Implement the transparent R1.5 candidate and ranking rules."""
    assumptions = dict(DEFAULT_R1_5_THRESHOLDS)
    if thresholds:
        assumptions.update(thresholds)
    records = list(records)

    candidates = defaultdict(list)
    excluded_unknown_mass = 0
    outside_mass_range = 0
    excluded_unknown_orbit_or_purpose = 0
    for row in records:
        mass = _row_value(row, "launch_mass_kg")
        try:
            mass = float(mass) if mass is not None else None
        except (TypeError, ValueError):
            mass = None
        if mass is None or not math.isfinite(mass):
            excluded_unknown_mass += 1
            continue
        if mass < assumptions["mass_min"] or mass > assumptions["mass_max"]:
            outside_mass_range += 1
            continue
        orbit = clean_optional_text(_row_value(row, "class_of_orbit"))
        orbit_type = clean_optional_text(_row_value(row, "type_of_orbit"))
        purpose = clean_optional_text(_row_value(row, "purpose"))
        if not orbit or not orbit_type or not purpose:
            excluded_unknown_orbit_or_purpose += 1
            continue
        candidates[(mass_range_label(assumptions["mass_min"], assumptions["mass_max"]),
                    orbit, orbit_type, purpose)].append(row)

    qualified = []
    recommendations = []
    for (mass_label, orbit, orbit_type, purpose), candidate_rows in candidates.items():
        commercial = commercial_share(candidate_rows)
        demand = commercial["commercial_volume"]
        share = commercial["commercial_share"]
        if demand < assumptions["minimum_commercial_demand"]:
            continue
        if share is None or share < assumptions["minimum_commercial_share"]:
            continue

        provider = provider_concentration(candidate_rows)
        provider_signal = 0
        provider_rules = []
        if provider["known_vehicle"] >= assumptions["minimum_provider_records"]:
            top2_fired = provider["top2_share"] is not None and provider["top2_share"] >= assumptions["top2_share"]
            hhi_fired = provider["hhi"] is not None and provider["hhi"] >= assumptions["hhi"]
            if top2_fired or hhi_fired:
                provider_signal = 1
            if top2_fired:
                provider_rules.append(
                    "Top-2 vehicle share fired at {:.1f}% (threshold {:.1f}%).".format(
                        provider["top2_share"], assumptions["top2_share"]
                    )
                )
            if hhi_fired:
                provider_rules.append(
                    "HHI fired at {:.0f} (threshold {:.0f}).".format(
                        provider["hhi"], assumptions["hhi"]
                    )
                )
            if not provider_rules:
                provider_rules.append(
                    "No provider-concentration threshold fired; Top-2 {:.1f}% and HHI {:.0f}.".format(
                        provider["top2_share"], provider["hhi"]
                    )
                )
        else:
            provider_rules.append(
                "Provider concentration is insufficient: {} known provider records "
                "(minimum {}).".format(provider["known_vehicle"], assumptions["minimum_provider_records"])
            )

        country = coverage_proxy(candidate_rows, "operator_country")
        site = coverage_proxy(candidate_rows, "launch_site")
        coverage_rules = []
        narrow_signals = []
        country_fired = (
            country["known_values"] >= assumptions["minimum_coverage_records"]
            and country["coverage"] is not None
            and country["coverage"] >= assumptions["minimum_known_coverage"]
            and country["distinct_known"] <= assumptions["maximum_distinct_narrow_values"]
        )
        site_fired = (
            site["known_values"] >= assumptions["minimum_coverage_records"]
            and site["coverage"] is not None
            and site["coverage"] >= assumptions["minimum_known_coverage"]
            and site["distinct_known"] <= assumptions["maximum_distinct_narrow_values"]
        )
        if country_fired:
            narrow_signals.append("operator-country")
            coverage_rules.append(
                "Limited observed operator-country footprint fired: {:.1f}% coverage, "
                "{} distinct countries, {} known records.".format(
                    country["coverage"], country["distinct_known"], country["known_values"]
                )
            )
        elif country["known_values"] < assumptions["minimum_coverage_records"]:
            coverage_rules.append(
                "Operator-country coverage is insufficient: {} known records "
                "(minimum {}).".format(country["known_values"], assumptions["minimum_coverage_records"])
            )
        else:
            coverage_rules.append(
                "No narrow operator-country footprint fired: {:.1f}% coverage, "
                "{} distinct countries.".format(country["coverage"], country["distinct_known"])
            )

        if site_fired:
            narrow_signals.append("launch-site")
            coverage_rules.append(
                "Limited observed launch-site footprint fired: {:.1f}% coverage, "
                "{} distinct sites, {} known records.".format(
                    site["coverage"], site["distinct_known"], site["known_values"]
                )
            )
        elif site["known_values"] < assumptions["minimum_coverage_records"]:
            coverage_rules.append(
                "Launch-site coverage is insufficient: {} known records "
                "(minimum {}).".format(site["known_values"], assumptions["minimum_coverage_records"])
            )
        else:
            coverage_rules.append(
                "No narrow launch-site footprint fired: {:.1f}% coverage, "
                "{} distinct sites.".format(site["coverage"], site["distinct_known"])
            )

        score = provider_signal + (1 if narrow_signals else 0)
        label = "{} | {} | {} | {}".format(mass_label, orbit, orbit_type, purpose)
        item = {
            "candidate_label": label,
            "mass_range": mass_label,
            "class_of_orbit": orbit,
            "type_of_orbit": orbit_type,
            "purpose": purpose,
            "candidate_records": len(candidate_rows),
            "commercial_demand": demand,
            "commercial_share": share,
            "known_users": commercial["known_users"],
            "unknown_users": commercial["unknown_users"],
            "provider": provider,
            "operator_country": country,
            "launch_site": site,
            "provider_concentration_signal": provider_signal,
            "narrow_coverage_signal": 1 if narrow_signals else 0,
            "narrow_coverage_types": narrow_signals,
            "priority_score": score,
            "fired_rules": (
                [
                    "Commercial demand fired at {} records (minimum {}).".format(
                        demand, assumptions["minimum_commercial_demand"]
                    ),
                    "Commercial share fired at {:.1f}% (minimum {:.1f}% among {} known Users records).".format(
                        share, assumptions["minimum_commercial_share"], commercial["known_users"]
                    ),
                ]
                + provider_rules + coverage_rules
            ),
            "rationale": (
                (
                    "Recommended gap for further validation (priority score {}): "
                    "{} commercial records, {:.1f}% commercial share among {} known Users "
                    "records; at least one gap signal fired."
                ).format(score, demand, share, commercial["known_users"])
                if score >= 1
                else (
                    "Demand-evidence-only candidate (priority score 0): {} commercial records, "
                    "{:.1f}% commercial share among {} known Users records, but no gap signal "
                    "fired; this is not a market-entry recommendation."
                ).format(demand, share, commercial["known_users"])
            ),
            "disclaimer": DISCLAIMER,
        }
        qualified.append(item)
        if score >= 1:
            recommendations.append(item)

    qualified.sort(
        key=lambda item: (-item["priority_score"], -item["commercial_demand"],
                          item["candidate_label"].casefold())
    )
    recommendations.sort(
        key=lambda item: (-item["priority_score"], -item["commercial_demand"],
                          item["candidate_label"].casefold())
    )
    return {
        "assumptions": assumptions,
        "qualified_candidates": qualified,
        "recommendations": recommendations,
        "coverage_summary": {
            "input_rows": len(records),
            "excluded_unknown_mass": excluded_unknown_mass,
            "outside_mass_range": outside_mass_range,
            "excluded_unknown_orbit_or_purpose": excluded_unknown_orbit_or_purpose,
        },
        "disclaimer": DISCLAIMER,
        "snapshot": AS_OF_DATE,
    }


def r1_5_engine(records: Iterable, thresholds: Mapping | None = None) -> dict:
    return opportunity_engine(records, thresholds)


def calculate_opportunity_recommendations(records: Iterable, thresholds: Mapping | None = None) -> dict:
    return opportunity_engine(records, thresholds)
