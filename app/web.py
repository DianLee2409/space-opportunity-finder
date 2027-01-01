"""Presentation-tier Flask routes (R2 / R4 / R5; DFD 4.0; UML UC1-UC4)."""

from __future__ import annotations

import plotly.graph_objects as go
from flask import Blueprint, Flask, abort, current_app, jsonify, render_template, request, url_for
from plotly.offline import plot

from .db import check_db_health
from .services import (
    FILTER_FIELDS,
    SORTABLE_COLUMNS,
    annual_launch_trends,
    commercial_share,
    get_entity_profile,
    get_filter_options,
    get_satellite_detail,
    is_commercial,
    known_value_summary,
    opportunity_engine,
    query_matching_records,
    query_satellites,
    validate_filters,
)


web = Blueprint("web", __name__)

FILTER_LABELS = {
    "mass_min": "Minimum launch mass (kg)",
    "mass_max": "Maximum launch mass (kg)",
    "norad_number": "NORAD number",
    "satellite_name": "Satellite name (contains)",
    "launch_date": "Launch date (contains)",
    "source_provenance": "Source provenance (contains)",
    "class_of_orbit": "Class of orbit",
    "type_of_orbit": "Type of orbit",
    "users": "Users",
    "purpose": "Purpose",
    "launch_vehicle": "Launch vehicle",
    "launch_site": "Launch site",
    "operator_owner": "Operator / owner",
    "operator_country": "Country of operator / owner",
}

DETAIL_FIELDS = (
    ("satellite_name", "Satellite name"),
    ("norad_number", "NORAD number"),
    ("launch_mass_kg", "Launch mass (kg)"),
    ("class_of_orbit", "Class of orbit"),
    ("type_of_orbit", "Type of orbit"),
    ("users", "Users"),
    ("purpose", "Purpose"),
    ("launch_vehicle", "Launch vehicle"),
    ("launch_site", "Launch site"),
    ("operator_owner", "Operator / owner"),
    ("operator_country", "Country of operator / owner"),
    ("launch_date", "Launch date"),
    ("source_provenance", "Source provenance"),
)

ATTRIBUTION = (
    "UCS Satellite Database, static snapshot as of 1 May 2023. "
    "The UCS dataset has no direct launch cost; recommendations are transparent "
    "proxies, not financial forecasts."
)


def _db_path():
    return current_app.config["DATABASE_PATH"]


def _request_filters():
    return {field: request.args.get(field) for field in FILTER_FIELDS if field in request.args}


def _filter_context(validation):
    values = dict(validation["normalized"])
    for field in FILTER_FIELDS:
        if field in request.args:
            values[field] = request.args.get(field)
    return {
        "values": values,
        "errors": validation["errors"],
        "options": get_filter_options(db_path=_db_path()),
        "filter_labels": FILTER_LABELS,
    }


def _chart_div(figure):
    return plot(
        figure,
        output_type="div",
        include_plotlyjs=False,
        config={"responsive": True, "displaylogo": False},
    )


def _opportunity_map(candidates):
    figure = go.Figure()
    if candidates:
        sizes = [max(item["candidate_records"], 1) for item in candidates]
        figure.add_trace(go.Scatter(
            x=[item["commercial_demand"] for item in candidates],
            y=[item["provider"]["top2_share"] for item in candidates],
            mode="markers",
            text=[item["candidate_label"] for item in candidates],
            customdata=[[
                item["candidate_records"],
                item["commercial_share"],
                item["known_users"],
                item["provider"]["known_vehicle"],
                item["provider"]["unknown_vehicle"],
                item["provider"]["hhi"],
                item["priority_score"],
            ] for item in candidates],
            marker={
                "size": sizes,
                "sizemode": "area",
                "sizeref": 2.0 * max(sizes) / (48.0 ** 2),
                "sizemin": 8,
                "color": [item["priority_score"] for item in candidates],
                "colorscale": "Viridis",
                "showscale": True,
                "colorbar": {
                    "title": "Priority score",
                    "tickmode": "array",
                    "tickvals": [0, 1, 2],
                },
                "line": {"width": 1, "color": "#ffffff"},
            },
            hovertemplate=(
                "<b>%{text}</b><br>Commercial demand: %{x}<br>"
                "Top-2 provider share: %{y:.1f}%<br>"
                "Candidate satellites: %{customdata[0]}<br>"
                "Commercial share: %{customdata[1]:.1f}% of %{customdata[2]} known Users<br>"
                "Known / unknown vehicle records: %{customdata[3]} / %{customdata[4]}<br>"
                "Provider HHI: %{customdata[5]:.0f}<br>"
                "Priority score: %{customdata[6]}<extra></extra>"
            ),
        ))
    else:
        figure.add_annotation(
            text="No qualified groups have known provider-concentration data for this population.",
            showarrow=False,
        )
    figure.update_layout(
        title="Multidimensional Opportunity Map",
        xaxis_title="Commercial demand (records)",
        yaxis_title="Top-2 launch-provider share (%)",
        template="plotly_white",
        margin={"l": 55, "r": 25, "t": 65, "b": 60},
        showlegend=False,
    )
    max_demand = max((item["commercial_demand"] for item in candidates), default=1)
    x_padding = max(1, max_demand * 0.08)
    figure.update_xaxes(range=[-x_padding, max_demand + x_padding])
    figure.update_yaxes(range=[0, 112])
    return _chart_div(figure)


def _trend_chart(trends):
    years = [
        "2023 (to 1 May)" if year == "2023" else year
        for year in trends["annual_counts"]
    ]
    counts = list(trends["annual_counts"].values())
    figure = go.Figure(go.Bar(x=years, y=counts, marker_color="#2878a5"))
    if not years:
        figure.add_annotation(
            text="No valid commercial launch dates through the snapshot cutoff.",
            showarrow=False,
        )
    figure.update_layout(
        title="Commercial Launch Trend by Year",
        xaxis_title="Launch year (through 1 May 2023)",
        yaxis_title="Commercial launches (records)",
        template="plotly_white",
        margin={"l": 55, "r": 25, "t": 65, "b": 60},
    )
    return _chart_div(figure)


@web.get("/")
def dashboard():
    """Render UC2/UC3 ranked analysis (R1.5, R4-US3; DFD 3.0/4.0)."""
    validation = validate_filters(_request_filters(), apply_default_mass=True)
    context = _filter_context(validation)
    if not validation["valid"]:
        return render_template("dashboard.html", **context, has_records=False,
                               status_code=400), 400

    result = query_matching_records(
        _request_filters(), apply_default_mass=True, db_path=_db_path()
    )
    rows = result["rows"]
    context["has_records"] = bool(rows)
    context["total_records"] = result["total"]
    context["corpus_total"] = query_satellites(
        {}, db_path=_db_path(), apply_default_mass=False
    )["total"]
    context["commercial"] = commercial_share(rows) if rows else None
    context["mass_summary"] = known_value_summary(rows, "launch_mass_kg") if rows else None
    context["date_summary"] = annual_launch_trends(rows) if rows else None
    context["known_date_count"] = (
        sum(context["date_summary"]["annual_counts"].values()) if rows else 0
    )
    context["unknown_date_count"] = (
        context["date_summary"]["unknown_dates"] if rows else 0
    )
    context["attribution"] = ATTRIBUTION

    if rows:
        engine = opportunity_engine(rows)
        commercial_rows = [row for row in rows if is_commercial(row["users"])]
        trends = annual_launch_trends(commercial_rows)
        candidates = engine["qualified_candidates"]
        map_candidates = [
            item for item in candidates if item["provider"]["top2_share"] is not None
        ]
        context.update({
            "recommendations": engine["recommendations"],
            "candidates": candidates,
            "assumptions": engine["assumptions"],
            "coverage_summary": engine["coverage_summary"],
            "map_chart": _opportunity_map(map_candidates),
            "trend_chart": _trend_chart(trends),
            "trend_years": trends["annual_counts"],
            "unknown_dates": trends["unknown_dates"],
            "valid_dates": sum(trends["annual_counts"].values()),
            "commercial_trend_records": len(commercial_rows),
            "map_candidates": map_candidates,
            "load_plotly": True,
        })
    else:
        context.update({
            "recommendations": [],
            "candidates": [],
            "assumptions": {},
            "coverage_summary": {},
            "map_chart": None,
            "trend_chart": None,
            "trend_years": {},
            "unknown_dates": 0,
            "valid_dates": 0,
            "commercial_trend_records": 0,
            "map_candidates": [],
            "load_plotly": True,
        })
    return render_template("dashboard.html", **context)


@web.get("/satellites")
def satellites():
    """Browse UC1 records with validated URL state (R2-US1/2/3; DFD 2.0/4.0)."""
    query_params = request.args.to_dict()
    validation = validate_filters(query_params, apply_default_mass=False)
    context = _filter_context(validation)
    context.update({
        "sort_fields": SORTABLE_COLUMNS,
        "sort_labels": FILTER_LABELS,
        "attribution": ATTRIBUTION,
    })
    if not validation["valid"]:
        context.update({"rows": [], "total": None, "total_pages": 0})
        return render_template("satellites.html", **context), 400

    result = query_satellites(
        query_params, db_path=_db_path(), apply_default_mass=False
    )
    context.update(result)
    context["corpus_total"] = query_satellites(
        {}, db_path=_db_path(), apply_default_mass=False
    )["total"]
    context["query_args"] = {
        key: value for key, value in result["filters"].items()
        if value is not None and key not in ("page",)
    }
    if result["total"] and result["page"] > result["total_pages"]:
        context["page_error"] = "Enter a page from 1 to {}.".format(
            result["total_pages"]
        )
        context["first_page_url"] = url_for(
            "web.satellites", **dict(context["query_args"], page=1)
        )
        return render_template("satellites.html", **context), 400
    context["previous_page_url"] = (
        url_for("web.satellites", **dict(context["query_args"], page=result["page"] - 1))
        if result["page"] > 1 else None
    )
    context["next_page_url"] = (
        url_for("web.satellites", **dict(context["query_args"], page=result["page"] + 1))
        if result["page"] < result["total_pages"] else None
    )
    return render_template("satellites.html", **context)


@web.get("/satellites/<int:satellite_id>")
def satellite_detail(satellite_id):
    """Show audited fields and provenance (UC4, R4-US6; DFD 4.0)."""
    record = get_satellite_detail(satellite_id, db_path=_db_path())
    if record is None:
        abort(404)
    return render_template(
        "satellite_detail.html",
        record=record,
        detail_fields=DETAIL_FIELDS,
        attribution=ATTRIBUTION,
    )


def _profile(entity_type, entity_name):
    profile = get_entity_profile(entity_type, entity_name, db_path=_db_path())
    if not profile["total"]:
        abort(404)
    records = profile["records"]
    return render_template(
        "profile.html",
        profile=profile,
        commercial=commercial_share(records),
        orbit_summary=known_value_summary(records, "class_of_orbit"),
        orbit_type_summary=known_value_summary(records, "type_of_orbit"),
        purpose_summary=known_value_summary(records, "purpose"),
        country_summary=known_value_summary(records, "operator_country"),
        site_summary=known_value_summary(records, "launch_site"),
        users_summary=known_value_summary(records, "users"),
        attribution=ATTRIBUTION,
    )


@web.get("/profiles/vehicle/<path:vehicle_name>")
def vehicle_profile(vehicle_name):
    """Show launch-vehicle context and records (UC4, R4-US4; DFD 4.0)."""
    return _profile("launch_vehicle", vehicle_name)


@web.get("/profiles/operator/<path:operator_name>")
def operator_profile(operator_name):
    """Show operator context and records (UC4, R4-US4; DFD 4.0)."""
    return _profile("operator_owner", operator_name)


@web.get("/health")
def health():
    """Expose read-only database health (R3-US3, UAT-09; DFD Data tier)."""
    result = check_db_health(_db_path())
    return jsonify(result), (200 if result["ok"] else 503)


def create_app(config=None, db_path=None):
    """Create the presentation tier without moving logic into HTTP handlers.

    R2/R4/R5, DFD 4.0 and UML UC1-UC4: routes adapt requests to app.services
    and app.db, while templates own presentation and accessibility.
    """
    app = Flask(__name__)
    app.config.update(SECRET_KEY="space-opportunity-finder", DATABASE_PATH=db_path)
    if config:
        app.config.update(config)
    app.register_blueprint(web)

    @app.errorhandler(400)
    def bad_request(_error):
        """Render a friendly 400 (R5-US3; UML sequence validation branch)."""
        return render_template("error.html", code=400, message="Please check the request and try again.",
                               attribution=ATTRIBUTION), 400

    @app.errorhandler(404)
    def not_found(_error):
        """Render a friendly 404 without implementation details (R5-US3; DFD 4.0)."""
        return render_template("error.html", code=404, message="That page or record was not found.",
                               attribution=ATTRIBUTION), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Log failures and render a generic 500 (R5-US3; DFD 4.0)."""
        original = getattr(error, "original_exception", None)
        if original is not None:
            app.logger.error("Unhandled web request failure", exc_info=(
                type(original), original, original.__traceback__
            ))
        else:
            app.logger.error("Unhandled web request failure: %s", error)
        return render_template("error.html", code=500,
                               message="The request could not be completed. Please try again later.",
                               attribution=ATTRIBUTION), 500

    return app
