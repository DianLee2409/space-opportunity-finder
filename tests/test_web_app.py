"""Presentation-tier acceptance tests (R2/R4/R5; DFD 4.0; UML UC1-UC4)."""

import sqlite3
from urllib.parse import quote

import pytest

import ingest
from app import create_app
from app.services import query_matching_records


@pytest.fixture
def client():
    app = create_app({"TESTING": True})
    return app.test_client()


def test_dashboard_renders_recommendations_charts_and_offline_alternatives(client):
    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Ranked Market-Entry Recommendations" in html
    assert "Multidimensional Opportunity Map" in html
    assert "Commercial Launch Trend by Year" in html
    assert '"title":{"text":"Multidimensional Opportunity Map"' not in html
    assert '"title":{"text":"Commercial Launch Trend by Year"' not in html
    assert '"height":460' in html
    assert '"height":480' in html
    assert '"margin":{"b":85,"l":60,"r":25,"t":115}' in html
    assert '"margin":{"b":85,"l":60,"r":30,"t":135}' in html
    assert '"x":0,"xanchor":"left","y":1.02,"yanchor":"bottom"' in html
    assert '"x":1,"xanchor":"right","y":1.02,"yanchor":"bottom"' in html
    assert '"x":0,"xanchor":"left","y":1.1,"yanchor":"bottom"' in html
    assert '"x":1,"xanchor":"right","y":1.1,"yanchor":"bottom"' in html
    assert '"x":0.01,"xanchor":"left","xref":"paper","y":0.96,"yanchor":"top"' in html
    assert '"rangemode":"tozero"' in html
    assert '"y":-0.24' not in html
    assert '"modeBarButtonsToRemove": ["select2d", "lasso2d"]' in html
    assert '"scrollZoom": true' in html
    assert '"doubleClick": "reset"' in html
    assert '"modeBarButtonsToAdd": ["drawline", "drawrect", "drawopenpath", "eraseshape"]' in html
    assert '"shapePosition": true' in html
    assert '"newshape":{"line":{"color":"#0f766e","width":2}}' in html
    assert '"dragmode":"pan"' in html
    assert '"minallowed":0' in html
    assert '"yaxis.maxallowed":112' in html
    assert '"yaxis.maxallowed":10500' in html
    assert '"spikemode":"across"' in html
    assert 'event.key!=="Backspace"' in html
    assert "active.isContentEditable" in html
    assert "/^(INPUT|TEXTAREA|SELECT)$/.test(active.tagName)" in html
    assert "event.preventDefault()" in html
    assert "Plotly.relayout(activeChart,{shapes:updated})" in html
    assert "threshold_ref" in html
    assert html.count("Tip: Scroll to zoom") == 2
    assert "plotly_relayout" in html
    assert "Opportunity map data table (accessible alternative)" in html
    assert "Launch trend data table (accessible alternative)" in html
    assert "known commercial launch-vehicle records" in html
    assert '"range":[0,112]' in html
    assert '"range":[-' in html
    assert "Priority 2 (Strong Gap Signal)" in html
    assert "Priority 1 (Moderate Gap Signal)" in html
    assert "Priority 0 (Demand Evidence Only)" in html
    assert "Linear X" in html
    assert "Log X" in html
    assert "Top-2 Provider Share (%)" in html
    assert "HHI Index" in html
    assert "High-concentration threshold: 2,500" in html
    assert "Distinct countries" in html
    assert "Distinct sites" in html
    assert "Click bubble to inspect matching satellites" in html
    assert "plotly_click" in html
    assert "class_of_orbit=LEO" in html
    assert "type_of_orbit=Polar" in html
    assert "purpose=Communications" in html
    assert "mass_min=50&amp;mass_max=200" in html
    assert (
        "mass_min=50&mass_max=200&class_of_orbit=LEO"
        "&type_of_orbit=Polar&purpose=Communications"
    ) in html
    assert "mass_min=50&mass_max=200&launch_date=2021" in html
    assert "launch_date=2021" in html
    assert "Annual Total" in html
    assert "By Purpose" in html
    assert "Cumulative" in html
    assert "2005\\u20132019" in html
    assert "2020\\u20132023" in html
    assert "All years" in html
    assert "Peak year:" in html
    assert "2023*" in html
    assert "*2023: Partial year — snapshot cutoff on 1 May 2023." in html
    assert '"hovermode":"x unified"' in html
    assert '"texttemplate":"%{y}"' in html
    assert '"textposition":"outside"' in html
    assert '"cliponaxis":false' in html
    assert "2023 (to 1 May)" in html
    assert '"initialTimeframe": "All years"' in html
    assert '"xRange": [-0.5' in html
    assert '"yCeilings": {"Annual Total":' in html
    assert "Top-2 provider share:" in html
    assert " | HHI:" in html
    assert " commercial records; " not in html
    assert "UCS Satellite Database, static snapshot as of 1 May 2023" in html
    assert "no direct launch cost" in html
    assert "transparent proxies, not financial forecasts" in html
    assert "/static/js/plotly.min.js" in html
    assert not any(host in html.lower() for host in (
        "cdn.plot.ly", "googleapis", "unpkg", "jsdelivr",
    ))
    assert client.get("/static/js/plotly.min.js").status_code == 200


def test_trend_timeframes_follow_filtered_year_range(client):
    response = client.get("/?launch_date=2021")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "2020\\u20132021" in html
    assert "2005\\u20132019" not in html
    assert "2023\\u2013" not in html
    assert "*2023: Partial year" not in html


def test_satellite_browser_defaults_to_all_records_and_paginates(client):
    response = client.get("/satellites")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "7,560" in html or "7560" in html
    assert "Page 1 of" in html
    assert "Next page" in html
    assert "of 7560 total snapshot records" in html
    assert "Satellite name (contains)" in html
    assert "Source provenance (contains)" in html


def test_satellite_table_links_operator_profiles(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(row for row in records if row["operator_owner"])
    response = client.get("/satellites", query_string={
        "operator_owner": record["operator_owner"],
    })
    html = response.get_data(as_text=True)
    operator_url = "/profiles/operator/{}".format(
        quote(record["operator_owner"], safe="")
    )

    assert response.status_code == 200
    assert "<th scope=\"col\">Operator</th>" in html
    assert 'href="{}"'.format(operator_url) in html
    assert record["operator_owner"] in html
    assert client.get(operator_url).status_code == 200


def test_jump_to_page_preserves_active_filters_and_sort(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(
        row for row in records
        if row["operator_owner"] and row["satellite_name"] and row["launch_mass_kg"] is not None
    )
    response = client.get("/satellites", query_string={
        "operator_owner": record["operator_owner"],
        "satellite_name": record["satellite_name"],
        "mass_min": "0",
        "sort": "launch_date",
        "sort_dir": "desc",
        "per_page": "25",
    })
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert '<label for="jump-page">Go to page</label>' in html
    assert 'id="jump-page" name="page" type="number" min="1" max="' in html
    assert 'type="hidden" name="operator_owner" value="{}"'.format(
        record["operator_owner"]
    ) in html
    assert 'type="hidden" name="satellite_name" value="{}"'.format(
        record["satellite_name"]
    ) in html
    assert 'type="hidden" name="mass_min" value="0.0"' in html
    assert 'type="hidden" name="sort" value="launch_date"' in html
    assert 'type="hidden" name="sort_dir" value="desc"' in html
    assert 'type="hidden" name="per_page" value="25"' in html


def test_out_of_range_satellite_page_shows_friendly_field_error(client):
    response = client.get("/satellites?page=999")
    html = response.get_data(as_text=True)

    assert response.status_code == 400
    assert "Enter a page from 1 to " in html
    assert 'id="jump-page" name="page" type="number" min="1"' in html
    assert 'value="999"' in html
    assert "Traceback" not in html


def test_audited_field_filters_combine_and_survive_shared_url(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(
        row for row in records
        if all(row[field] for field in (
            "satellite_name", "norad_number", "launch_date", "source_provenance",
            "class_of_orbit", "type_of_orbit", "users", "purpose", "launch_vehicle",
            "launch_site", "operator_owner", "operator_country",
        ))
    )
    query = {
        "satellite_name": record["satellite_name"],
        "norad_number": str(record["norad_number"]),
        "launch_date": record["launch_date"],
        "source_provenance": record["source_provenance"][:20],
        "class_of_orbit": record["class_of_orbit"],
        "type_of_orbit": record["type_of_orbit"],
        "users": record["users"],
        "purpose": record["purpose"],
        "launch_vehicle": record["launch_vehicle"],
        "launch_site": record["launch_site"],
        "operator_owner": record["operator_owner"],
        "operator_country": record["operator_country"],
    }

    response = client.get("/satellites", query_string=query)
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "<strong>1</strong>" in html
    assert "matching records of 7560 total snapshot records" in html
    assert record["satellite_name"] in html


def test_pagination_and_allowlisted_sort_controls_are_server_side(client):
    response = client.get("/satellites?sort=launch_mass_kg&sort_dir=desc&per_page=25")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Page 1 of" in html
    assert "Next page" in html
    assert 'value="25" selected' in html


def test_malformed_mass_is_a_friendly_preserved_field_error(client):
    response = client.get("/satellites?mass_min=abc")
    html = response.get_data(as_text=True)

    assert response.status_code == 400
    assert 'value="abc"' in html
    assert "Enter a non-negative number for mass min." in html
    assert "Traceback" not in html
    assert "sqlite3" not in html


def test_zero_match_filter_has_clean_empty_state_without_summary_metrics(client):
    response = client.get("/satellites?operator_country=No%20such%20country")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "No matching satellites" in html
    assert "There are no records for these filters" in html
    assert "Evidence at a glance" not in html
    assert "Traceback" not in html


def test_dashboard_zero_result_does_not_render_empty_plotly_charts(client):
    response = client.get("/?mass_min=99999&mass_max=99999")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "No matching satellite records" in html
    assert "Plotly.newPlot" not in html
    assert "plotly_click" not in html


def test_detail_vehicle_and_operator_profiles_render(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(
        row for row in records if row["launch_vehicle"] and row["operator_owner"]
    )

    detail_response = client.get("/satellites/{}".format(record["satellite_id"]))
    detail_html = detail_response.get_data(as_text=True)
    assert detail_response.status_code == 200
    assert "Audited UCS fields" in detail_html
    assert "Source provenance" in detail_html

    vehicle_url = "/profiles/vehicle/{}".format(quote(record["launch_vehicle"], safe=""))
    assert '<dt>Launch vehicle</dt><dd><a href="{}">{}</a></dd>'.format(
        vehicle_url, record["launch_vehicle"]
    ) in detail_html
    vehicle_response = client.get(vehicle_url)
    assert vehicle_response.status_code == 200
    assert "Associated satellites" in vehicle_response.get_data(as_text=True)
    assert "Commercial share" in vehicle_response.get_data(as_text=True)
    assert "Operator country" in vehicle_response.get_data(as_text=True)

    operator_url = "/profiles/operator/{}".format(quote(record["operator_owner"], safe=""))
    assert '<dt>Operator / owner</dt><dd><a href="{}">{}</a></dd>'.format(
        operator_url, record["operator_owner"]
    ) in detail_html
    operator_response = client.get(operator_url)
    assert operator_response.status_code == 200
    assert "Associated satellites" in operator_response.get_data(as_text=True)
    assert "Launch site" in operator_response.get_data(as_text=True)
    assert "unknown of" in operator_response.get_data(as_text=True)


def test_vehicle_profile_links_operator_names_with_slashes(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(
        row for row in records
        if row["launch_vehicle"] and row["operator_owner"] and "/" in row["operator_owner"]
    )
    vehicle_url = "/profiles/vehicle/{}".format(quote(record["launch_vehicle"], safe=""))
    response = client.get(vehicle_url)
    html = response.get_data(as_text=True)
    operator_url = "/profiles/operator/{}".format(
        quote(record["operator_owner"], safe="/")
    )

    assert response.status_code == 200
    assert '<th scope="col">Operator / owner</th>' in html
    assert 'href="{}"'.format(operator_url) in html
    assert record["operator_owner"] in html
    assert client.get(operator_url).status_code == 200


def test_operator_profile_links_launch_vehicles_instead_of_operator_column(client):
    records = query_matching_records(apply_default_mass=False)["rows"]
    record = next(
        row for row in records
        if row["launch_vehicle"] and row["operator_owner"]
    )
    operator_url = "/profiles/operator/{}".format(quote(record["operator_owner"], safe=""))
    response = client.get(operator_url)
    html = response.get_data(as_text=True)
    vehicle_url = "/profiles/vehicle/{}".format(quote(record["launch_vehicle"], safe=""))

    assert response.status_code == 200
    assert '<th scope="col">Launch vehicle</th>' in html
    assert '<th scope="col">Operator / owner</th>' not in html
    assert 'href="{}"'.format(vehicle_url) in html
    assert record["launch_vehicle"] in html
    assert client.get(vehicle_url).status_code == 200


def test_health_uses_database_health_threshold(client, tmp_path):
    healthy = client.get("/health")
    assert healthy.status_code == 200
    assert healthy.json["ok"] is True
    assert healthy.json["row_count"] >= 2000

    database_path = tmp_path / "small.db"
    connection = sqlite3.connect(database_path)
    try:
        connection.executescript(ingest.SCHEMA_SQL)
        connection.execute(
            """
            INSERT INTO dataset_meta (
                dataset_id, source, as_of_date, licence, imported_row_count,
                mapping_version, source_sha256
            ) VALUES (1, 'test', '1 May 2023', 'test', 1, 'test', 'test')
            """
        )
        connection.execute(
            "INSERT INTO satellites (source_row, satellite_name) VALUES (2, 'Test Satellite')"
        )
        connection.commit()
    finally:
        connection.close()

    unhealthy_client = create_app(
        {"TESTING": True}, db_path=database_path
    ).test_client()
    unhealthy = unhealthy_client.get("/health")
    assert unhealthy.status_code == 503
    assert unhealthy.json["ok"] is False
    assert unhealthy.json["row_count"] == 1


def test_web_pages_do_not_reference_external_cdn_assets(client):
    for path in ("/", "/satellites", "/satellites/1"):
        html = client.get(path).get_data(as_text=True).lower()
        assert not any(host in html for host in (
            "cdn.plot.ly", "googleapis", "unpkg", "jsdelivr",
        ))


def test_custom_404_and_500_pages_do_not_expose_exceptions(tmp_path):
    missing_database = tmp_path / "missing.db"
    app = create_app({"TESTING": False}, db_path=missing_database)
    client = app.test_client()

    not_found = client.get("/not-a-route")
    assert not_found.status_code == 404
    assert "That page or record was not found." in not_found.get_data(as_text=True)
    assert "Traceback" not in not_found.get_data(as_text=True)

    failed_request = client.get("/satellites")
    assert failed_request.status_code == 500
    assert "The request could not be completed." in failed_request.get_data(as_text=True)
    assert "Traceback" not in failed_request.get_data(as_text=True)
    assert "missing.db" not in failed_request.get_data(as_text=True)
