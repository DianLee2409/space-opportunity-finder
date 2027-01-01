# UCS Data Dictionary and Opportunity Rules

## Scope and provenance

The proposed store is a denormalized, single-row-per-satellite SQLite database. It has one `satellites` table and one small `dataset_meta` table; it is not an operational write database. The audited workbook is `data/ucs_satellites.xlsx`, worksheet `Sheet1`, with 7,560 named satellite rows. The static snapshot is described in the requirements as current through **1 May 2023**.

The raw mass header is `Launch Mass (kg.)`, not `Launch Mass (kg)`. The two identity fields are `Name of Satellite, Alternate Names` and `NORAD Number`. Preserve source category values rather than silently recoding them. UCS use is permitted with attribution per the discovery requirements; store the full verified attribution/licence notice from the bundled source materials. Do not invent an SPDX identifier if the source does not supply one.

## SQLite schema

`satellites` contains the source-backed record fields, import row identity, and provenance. `dataset_meta` contains one row for the imported snapshot. The following is a schema design, not application code:

```sql
CREATE TABLE satellites (
    satellite_id       INTEGER PRIMARY KEY,
    source_row         INTEGER NOT NULL UNIQUE CHECK (source_row >= 2),
    satellite_name     TEXT NOT NULL CHECK (length(trim(satellite_name)) > 0),
    norad_number       INTEGER CHECK (norad_number IS NULL OR norad_number > 0),
    launch_mass_kg     REAL CHECK (launch_mass_kg IS NULL OR launch_mass_kg >= 0),
    class_of_orbit     TEXT,
    type_of_orbit      TEXT,
    users              TEXT,
    purpose            TEXT,
    launch_vehicle     TEXT,
    launch_site        TEXT,
    operator_owner     TEXT,
    operator_country   TEXT,
    launch_date        TEXT,
    source_provenance  TEXT
);

CREATE INDEX idx_satellites_mass ON satellites(launch_mass_kg);
CREATE INDEX idx_satellites_orbit ON satellites(class_of_orbit, type_of_orbit);
CREATE INDEX idx_satellites_purpose_users ON satellites(purpose, users);
CREATE INDEX idx_satellites_vehicle ON satellites(launch_vehicle);
CREATE INDEX idx_satellites_operator_country ON satellites(operator_country);
CREATE INDEX idx_satellites_launch_date ON satellites(launch_date);

CREATE TABLE dataset_meta (
    dataset_id          INTEGER PRIMARY KEY CHECK (dataset_id = 1),
    source              TEXT NOT NULL,
    as_of_date          TEXT NOT NULL,
    licence             TEXT NOT NULL,
    imported_row_count  INTEGER NOT NULL CHECK (imported_row_count >= 0),
    mapping_version     TEXT NOT NULL,
    source_sha256       TEXT NOT NULL
);
```

At runtime, the application opens `data/space.db` read-only. The database is created and seeded during the Docker image build. Health validation requires the expected schema and at least 2,000 satellite records; the currently audited input has 7,560.

## Four-column data dictionary

| Column Name (SQLite) | Raw UCS Source Column | Data Type & Constraints | Cleaning Rules & Business Purpose |
|---|---|---|---|
| `satellites.satellite_id` | Generated | `INTEGER PRIMARY KEY` | Local stable row key; not a UCS identifier. |
| `satellites.source_row` | Generated from Excel worksheet row number | `INTEGER NOT NULL UNIQUE`, at least 2 | Retains source-row traceability and makes deterministic imports diagnosable. |
| `satellites.satellite_name` | `Name of Satellite, Alternate Names` | `TEXT NOT NULL`, non-empty after trim | Trim surrounding whitespace; preserve the source name and alternate names for browsing and record profiles. |
| `satellites.norad_number` | `NORAD Number` | Nullable `INTEGER`, positive when present | Parse valid positive identifiers; invalid or blank input becomes `NULL` with an import diagnostic. Do not impose uniqueness without validating the source. |
| `satellites.launch_mass_kg` | `Launch Mass (kg.)` | Nullable `REAL`, non-negative when present | Strip surrounding whitespace and thousands-separator commas (for example, `"1,250"` becomes `1250`) before numeric parsing. Blank, nonnumeric, or negative values become `NULL` and are reported as invalid/missing; never zero-fill. Exclude `NULL` values from mass calculations and show them as unknown. |
| `satellites.class_of_orbit` | `Class of Orbit` | Nullable `TEXT` | Trim surrounding whitespace; preserve source label and keep distinct from orbit type. `NULL` remains unknown and is excluded from known-value orbit totals. |
| `satellites.type_of_orbit` | `Type of Orbit` | Nullable `TEXT` | Trim surrounding whitespace; preserve source label. `NULL` remains unknown and is excluded from known-value orbit totals. |
| `satellites.users` | `Users` | Nullable `TEXT` | Trim surrounding whitespace and preserve the full source value, including combined categories. Delimit category tokens with `/`, `,`, or `;`; trim and compare tokens case-insensitively when checking for the `Commercial` token. Do not match substrings such as `Non-commercial`. |
| `satellites.purpose` | `Purpose` | Nullable `TEXT` | Trim surrounding whitespace; preserve source category for purpose breakdowns. Do not infer a missing purpose. |
| `satellites.launch_vehicle` | `Launch Vehicle` | Nullable `TEXT` | Trim surrounding whitespace; preserve source label for vehicle rankings and concentration metrics. Unknown values are excluded from provider denominators and reported separately. |
| `satellites.launch_site` | `Launch Site` | Nullable `TEXT` | Trim surrounding whitespace; preserve source label for site counts. Do not infer a site's country from its name. |
| `satellites.operator_owner` | `Operator/Owner` | Nullable `TEXT` | Trim surrounding whitespace; preserve source label for operator profiles and concentration views. |
| `satellites.operator_country` | `Country of Operator/Owner` | Nullable `TEXT` | Trim surrounding whitespace; use only this source field for operator-country summaries. Do not infer a country from the company or launch site. |
| `satellites.launch_date` | `Date of Launch` | Nullable ISO-8601 `TEXT` (`YYYY-MM-DD`) | Parse valid dates and store normalized dates. Missing or invalid dates remain `NULL`, never zero-filled; exclude from annual counts and report unknown-date counts. Do not extrapolate past 1 May 2023. |
| `satellites.source_provenance` | `Source Used for Orbital Data`; each non-empty `Source` column | Nullable `TEXT` | Preserve non-empty source values with their source-column position/label. The workbook repeats the raw `Source` header, so map by source column position rather than relying on a unique header name. Expose provenance on record detail. |
| `dataset_meta.dataset_id` | Generated | `INTEGER PRIMARY KEY CHECK (dataset_id = 1)` | Enforces the single-snapshot metadata row. |
| `dataset_meta.source` | Import configuration | `TEXT NOT NULL` | Identify the UCS Satellite Database and bundled source file for attribution and reproducibility. |
| `dataset_meta.as_of_date` | Import configuration | `TEXT NOT NULL` | Store the snapshot date exactly as `1 May 2023`; display it to users. |
| `dataset_meta.licence` | Verified bundled source notice | `TEXT NOT NULL` | Store the verified default attribution text exactly as: "Free and unrestricted use with attribution to Union of Concerned Scientists (UCS Satellite Database, current through 1 May 2023)." |
| `dataset_meta.imported_row_count` | Import result | `INTEGER NOT NULL`, at least 0 | Store successfully imported satellite rows; current audited workbook expectation is 7,560. |
| `dataset_meta.mapping_version` | Import configuration | `TEXT NOT NULL` | Identify the explicit UCS header mapping version used for deterministic rebuilds. |
| `dataset_meta.source_sha256` | Generated at import | `TEXT NOT NULL` | Identify the exact source artifact used to create the static database. |

## R1.5 Market Opportunity Engine

The following are **configurable product assumptions**, not interview-derived facts or claims established by UCS. The UI and recommendation details must expose the thresholds, actual denominators, counts of unknown values, and rules that fired.

### Candidate and measure definitions

1. **Default analysis population:** include records with a valid, known `launch_mass_kg` from **50 through 200 kg inclusive**. Both endpoints are configurable. Unknown, negative, and nonnumeric masses are excluded and counted as unknown/invalid.
2. **Candidate niche key:** mass range + known `class_of_orbit` + known `type_of_orbit` + known `purpose`. Candidate-defining unknowns remain visible in coverage counts but do not form a recommendation candidate.
3. **Commercial demand volume:** number of candidate records whose `users` value has `Commercial` as an exact, case-insensitive category token delimited by `/`, `,`, or `;` (tokens are trimmed before comparison). For example, split `Government / Commercial / Civil` and match `Commercial`, but do not match `Non-commercial` as a substring. Each satellite row counts once.
4. **Commercial share:** `commercial demand volume / candidate records with known users × 100`. The denominator and unknown-`Users` count are displayed. A zero denominator yields unknown, not zero percent.
5. **Launch-provider concentration:** among commercial candidate records with a known `launch_vehicle`, sort vehicle record counts descending. `Top-2 share = (records assigned to the two most frequent vehicles / records with known vehicle) × 100`. `HHI = 10,000 × sum((vehicle count / known-vehicle count)^2)`. Show the known-vehicle denominator and unknown count. A zero denominator makes both measures unknown. Treat each preserved source value as one provider category.
6. **Regional coverage-gap proxy:** show counts of distinct known `operator_country` values and known `launch_site` values among commercial candidate records, plus each known-value coverage rate against commercial demand volume. A narrow-footprint flag is eligible only if the corresponding known-value coverage is at least 80% and at least five values are known. Flag limited observed operator-country coverage when there are at most two distinct countries; flag limited observed launch-site diversity when there are at most two distinct sites. These are coverage proxies only: the dataset has no operator customer geography or launch-site country mapping, so it cannot establish a genuinely underserved region or infer a site's region.

### Default eligibility and ranking rules

| Rule | Default threshold | Effect |
|---|---:|---|
| Minimum commercial demand volume | 5 records | Candidate must meet this to qualify for ranking. |
| Minimum commercial share | 20% | Candidate must meet this among records with known `Users`. |
| Minimum known provider records for a concentration flag | 5 records | Below this, concentration is unknown/insufficient and earns no flag. |
| High provider concentration | Top-2 share at least 60% **or** HHI at least 2,500 | Adds one concentration signal. If measures disagree, disclose both and state which threshold fired. |
| Minimum known operator-country/site values for a coverage flag | 5 records | Below this, coverage is unknown/insufficient and earns no flag. |
| Narrow observed footprint | At least 80% known coverage and at most 2 distinct values | Adds one limited-coverage signal for operator countries and/or launch sites, reported separately. |

Candidates qualify only when both minimum commercial demand and minimum commercial share are met. For each qualified candidate, assign:

`priority_score = provider_concentration_signal (0 or 1) + narrow_coverage_signal (0 or 1)`

`narrow_coverage_signal` is 1 if either the operator-country or launch-site rule fires; otherwise 0. A candidate is labelled a **Market-Entry Recommendation for further validation** only when the score is at least 1. Qualified candidates with score 0 may be shown as demand evidence, but not recommended as a gap. Sort recommendations by score descending, commercial demand volume descending, then candidate labels alphabetically for deterministic ties. Include the exact fired rules and evidence in plain English.

Insufficient evidence never earns a gap signal. Every recommendation must say that it describes observed UCS-record patterns, not verified unmet demand; that the snapshot is as of 1 May 2023; and that UCS does not measure launch cost, customer intent, current launch capacity, team coverage, post-snapshot activity, revenue, profitability, or investment return. Do not label results forecasts or infer financial metrics.
