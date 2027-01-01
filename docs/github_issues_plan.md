# GitHub Issues Plan — Lab 2 Traceability

The following eight issues group the R1.1–R1.5 and R2–R5 requirements into implementation-sized, traceable work. Issue numbers are planning identifiers; they do not imply that GitHub issues have already been created. Build the static data path first, then analysis and browser features, with cross-cutting validation verified before release.

## Issue #1 — Import and browse the static UCS snapshot

- **Requirement IDs:** R1.1-US1, R1.1-US2
- **Design References (DFD / UML / Table):** DFD 1.0 and 4.0; UML UC1 and UC4; data dictionary `satellites`, `dataset_meta`.
- **Task Description:** Implement deterministic mapping of the versioned UCS snapshot to the single-table SQLite design; record metadata and provenance; expose paginated record browsing and individual satellite details.
- **Inputs:** `data/ucs_satellites.xlsx` / `Sheet1`; exact audited headers, including `Name of Satellite, Alternate Names`, `NORAD Number`, and `Launch Mass (kg.)`; mapping version and verified attribution text.
- **Outputs:** Seeded `data/space.db`, import diagnostics, browse results with total/filtered counts, and satellite detail fields with unknowns labeled.
- **Acceptance Criteria:**
  - Import the same source/version deterministically and record its hash, mapping version, and imported-row count.
  - Import the currently audited 7,560 named rows; require at least 2,000 rows for a healthy dataset.
  - Reject a missing required header with a clear field-mapping error; report invalid values by field/reason.
  - Satellite details retain source provenance and show missing values as unknown; they do not infer missing fields.
- **Dependencies:** None.

## Issue #2 — Filter mass, orbit, purpose, and user demand

- **Requirement IDs:** R1.2-US1, R1.2-US2, R1.3-US1, R1.3-US2
- **Design References (DFD / UML / Table):** DFD 2.0; UML UC1, UC2, and sequence diagram; data dictionary `launch_mass_kg`, `class_of_orbit`, `type_of_orbit`, `purpose`, `users`.
- **Task Description:** Add validated, combinable analysis filters and aggregations for inclusive mass ranges, orbit, purpose, and user type. Support the default 50–200 kg range and keep source distinctions and unknowns visible.
- **Inputs:** Validated filter values; satellite rows; configurable mass bounds.
- **Outputs:** Matching records, per-dimension counts, commercial share with known-`Users` denominator, and unknown/invalid counts.
- **Acceptance Criteria:**
  - Default mass bounds are 50–200 kg inclusive and can be changed.
  - Unknown, negative, or nonnumeric mass is excluded from mass calculations, retained as unknown, and never turned into zero.
  - Combined filters use AND semantics; orbit class and type remain distinct.
  - Commercial-share denominator includes only matching records with known `Users`; unknown orbit values remain visible in unknown counts, not known-orbit totals.
- **Dependencies:** #1.

## Issue #3 — Aggregate launch providers, sites, and regional evidence

- **Requirement IDs:** R1.4-US1, R1.4-US2, R1.4-US3
- **Design References (DFD / UML / Table):** DFD 2.0 and 3.0; UML UC2 and UC4; data dictionary `launch_vehicle`, `launch_site`, `operator_owner`, `operator_country`, `launch_date`.
- **Task Description:** Add provider/site rankings, operator and country summaries, and valid-date annual trends for the selected population.
- **Inputs:** Filtered records and their known/unknown provider, site, owner, operator-country, and launch-date values.
- **Outputs:** Counts, shares, denominators, unknown counts, concentration inputs, and annual launch totals with visible date range.
- **Acceptance Criteria:**
  - Vehicle/site rankings state record count and known-value denominator; unknown categories are reported separately.
  - Operator and country summaries state counts and shares. Country analysis uses only `Country of Operator/Owner`; it does not infer geography from a site or company name.
  - Annual counts use valid launch dates, report unknown dates, and do not extrapolate beyond 1 May 2023.
- **Dependencies:** #1 and #2.

## Issue #4 — Deliver transparent R1.5 market recommendations

- **Requirement IDs:** R1.5-US1, R1.5-US2, R1.5-US3
- **Design References (DFD / UML / Table):** DFD 3.0; UML UC2, UC3, and sequence diagram; data dictionary R1.5 formula and `satellites` measures.
- **Task Description:** Implement candidate grouping, commercial demand and share, Top-2 launch-provider share, HHI, limited observed coverage proxies, rule outcomes, deterministic ranking, and recommendation detail.
- **Inputs:** Filtered/aggregated records; configurable defaults and thresholds in the data dictionary.
- **Outputs:** Ranked candidates with matching volume, commercial share/denominator, provider measures/denominators, country/site coverage, unknown counts, fired rules, rationale, and underlying record/aggregate links.
- **Acceptance Criteria:**
  - Implement the documented defaults: inclusive 50–200 kg, minimum five commercial records, minimum 20% commercial share, high concentration at Top-2 share ≥60% or HHI ≥2,500, and coverage proxy thresholds as documented.
  - Show all assumptions as configurable product assumptions, not interview-derived facts; rank deterministically by score, volume, then candidate labels.
  - Missing or insufficient evidence cannot earn a gap signal; recommendations are explicitly proxies for further validation.
  - Show the 1 May 2023 snapshot and state that UCS has no direct launch-cost, customer-intent, current-capacity, team-coverage, revenue, profitability, or investment-return data. Do not produce a financial forecast.
- **Dependencies:** #2 and #3.

## Issue #5 — Implement browser filters, pagination, sorting, and shareable state

- **Requirement IDs:** R2-US1, R2-US2, R2-US3
- **Design References (DFD / UML / Table):** DFD 2.0 and 4.0; UML UC1 and sequence diagram; data dictionary source-to-column mappings.
- **Task Description:** Add server-side pagination, allowlisted sorting, controls for supported UCS filters, and URL-backed supported filter state.
- **Inputs:** Browser query parameters and supported source-field filters.
- **Outputs:** Paginated server-rendered result set with page, page size, total, filtered count, and reproducible filter URL.
- **Acceptance Criteria:**
  - Large populations are paginated server-side; changing a filter resets to page one.
  - Filter/sort options map only to actual imported fields; sort expressions are allowlisted.
  - Invalid values are preserved visibly or produce a clear no-results state; malformed numeric input gets a friendly validation response.
  - Reloading a valid shared URL recreates the same result set without storing personal data.
- **Dependencies:** #1 and #2.

## Issue #6 — Package the offline, read-only Docker deployment

- **Requirement IDs:** R3-US1, R3-US2, R3-US3, R3-US4
- **Design References (DFD / UML / Table):** DFD build-time 1.0 and runtime Data tier; UML UC1 (runtime access); data dictionary `dataset_meta` and read-only database contract.
- **Task Description:** Build the static SQLite database into the Docker image, pin the runtime and dependencies reproducibly, serve Flask on port 5000, and provide a database-health endpoint.
- **Inputs:** Bundled UCS workbook, versioned mapping/import process, pinned base/dependencies.
- **Outputs:** Self-contained image with `data/space.db`, read-only runtime database access, offline-capable web service, and `/health`.
- **Acceptance Criteria:**
  - `docker build -t <name> .` builds the image and seeds the database before serving traffic.
  - `docker run -p 5000:5000 <name>` serves on port 5000 and renders without internet access or runtime network/API calls.
  - Runtime opens SQLite read-only and does not import or update data.
  - `/health` returns HTTP 200 only when required tables/schema and at least 2,000 rows are available; unhealthy states are explicit.
  - Dependencies and Python base are pinned or equivalently reproducible; normal startup downloads nothing.
- **Dependencies:** #1.

## Issue #7 — Deliver accessible charts and entity profiles

- **Requirement IDs:** R4-US1, R4-US2, R4-US3, R4-US4, R4-US5, R4-US6
- **Design References (DFD / UML / Table):** DFD 4.0; UML UC2, UC3, and UC4; data dictionary field meanings, provenance, and R1.5 rule table.
- **Task Description:** Build interactive Plotly analysis views, accessible tabular/text equivalents, launch-vehicle/operator/satellite profiles, and source/assumption disclosures.
- **Inputs:** Filtered aggregates, ranked recommendations, UCS row details, and metadata.
- **Outputs:** Interactive charts, coverage notes, accessible alternatives, entity profiles, attribution, snapshot date, and disclaimers.
- **Acceptance Criteria:**
  - At least one Plotly view combines mass with orbit and/or purpose, commercial share, and launch-provider concentration; it responds to active filters.
  - Chart/table output states active filters, known and unknown counts, measures, denominators, and applicable assumptions.
  - Vehicle and operator profiles show available attributes, counts/shares, context, associated records, and unknown values without inferred facts.
  - Satellite detail includes all listed UCS fields and provenance.
  - Controls are semantic, labeled, keyboard-operable, and visibly focused; charts have text or tabular equivalents.
  - Identify UCS and “as of 1 May 2023”; disclose that UCS does not include direct launch cost and recommendations are not financial forecasts.
  - Plotly assets are served locally with zero CDN or external network requests, consistent with the Issue #6 offline Docker constraint.
- **Dependencies:** #2, #3, #4, and #5.

## Issue #8 — Validate inputs, failures, and release behavior

- **Requirement IDs:** R5-US1, R5-US2, R5-US3, R5-US4
- **Design References (DFD / UML / Table):** DFD 1.0–4.0; UML sequence validation alternative; all data dictionary constraints.
- **Task Description:** Add explicit import, filter, calculation, and database-failure handling plus automated tests for data, browser behavior, and offline deployment.
- **Inputs:** Valid and malformed import headers/rows, filters, empty result sets, database failure cases, and built Docker image.
- **Outputs:** Field/reason import diagnostics, friendly 400/404/5xx states, no-results/unknown states, and repeatable test results.
- **Acceptance Criteria:**
  - Validate required headers before committing records; report invalid rows by field and reason.
  - Zero matches produce a clear no-results view without fabricated summary metrics; missing values never become zero.
  - Database read failures remain explicit errors; malformed filters/routes do not expose stack traces.
  - Tests cover 2,000+ seed records, field mapping, filters, missing values, pagination, `/health`, Docker startup, and absence of runtime HTTP/scraping dependencies.
- **Dependencies:** #1, #2, #3, #4, #5, #6, and #7.
