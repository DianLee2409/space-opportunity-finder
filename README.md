# Space Opportunity Finder

Space Opportunity Finder is a Flask and SQLite data product for exploring the
commercial small-satellite launch opportunity from a bundled UCS snapshot.
It provides transparent satellite filtering and pagination, market
recommendations, launch-provider/operator profiles, accessible charts, and
source-level provenance. Recommendations are proxies for further validation,
not financial forecasts.

## Docker (recommended)

Build the reproducible image:

```bash
docker build -t space-opportunity-finder .
```

Run the web service:

```bash
docker run -p 5000:5000 space-opportunity-finder
```

Open `http://127.0.0.1:5000/`. The Flask service listens on container port
`5000`.

## Routes

- `/` — filtered opportunity dashboard
- `/satellites` — paginated satellite browser
- `/satellites/<id>` — satellite detail
- `/profiles/vehicle/<name>` — launch-vehicle profile
- `/profiles/operator/<name>` — operator profile
- `/health` — database health and row count

## Data attribution

The bundled UCS Satellite Database snapshot is **as of 1 May 2023**. UCS data
is available for free and unrestricted use with attribution to the Union of
Concerned Scientists (UCS Satellite Database).

The project does not add direct launch-cost, customer-intent, current-capacity,
revenue, profitability, or investment-return data.

## Local development

Create a virtual environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

Seed or refresh the SQLite database from the bundled workbook:

```bash
python ingest.py
```

Run the application:

```bash
python app.py
```

Run tests:

```bash
python -m pytest -v
```

## Repository guide

- `app/` — Flask application, templates, static assets, and database helpers
- `data/` — bundled UCS workbook and generated `space.db`
- `tests/` — Python and web acceptance tests
- `docs/` — requirements, architecture, data dictionary, and UAT documentation
- `discovery/` — interview transcripts and discovery notes
- `ingest.py` — deterministic workbook-to-SQLite importer
- `Dockerfile` — build-time database generation and container runtime