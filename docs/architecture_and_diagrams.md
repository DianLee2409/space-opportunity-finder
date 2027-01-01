# Architecture and Diagrams

## System boundary and operating assumptions

The system is a static-data decision-support application for the **Commercial Space Opportunity Analyst**. It uses the bundled UCS snapshot only: no live scraping, runtime API calls, or online data refresh. The audited workbook has 7,560 named satellite rows; the dataset is represented as current through **1 May 2023**. Recommendations are transparent proxies, not evidence that a niche is actually underserved or financially viable.

## Three-tier architecture

| Tier | Components | Responsibilities |
|---|---|---|
| Presentation | Flask routes, Jinja templates, Plotly views in the browser | Render paginated/filterable satellite records, entity profiles, charts and ranked recommendations. Show active filters, counts, denominators, unknown-value notes, provenance, assumptions, and the snapshot/no-launch-cost disclaimer. Provide semantic controls, keyboard access, visible focus, and table/text alternatives for charts. Plotly JavaScript MUST be bundled/served locally (for example, `app/static/js/plotly.min.js` copied from the installed `plotly` package at build time or `include_plotlyjs=True`), NEVER loaded from an external CDN, to guarantee UAT-10 offline rendering. |
| Logic | Request/input validation; query and aggregation services; R1.5 Rule-Based Opportunity Engine | Validate numeric and categorical filters against real UCS fields; use parameterized queries and an allowlist for sortable fields; calculate known-value counts, shares, concentration, coverage proxies, and recommendation ranking. Return explicit no-result/unknown/error states rather than fabricated metrics. |
| Data | Local SQLite `data/space.db`, created at Docker image build time | Store one `satellites` row per imported UCS record and one `dataset_meta` row. Open the database read-only at runtime. Keep source-to-column mapping, snapshot metadata, attribution, imported row count, and source provenance. No runtime import or external connection. |

### Build-time and runtime boundary

The Docker build consumes the bundled workbook and a versioned header mapping to produce `data/space.db`; schema/import validation must complete before the image is runnable. The image contains the completed static database. At startup, Flask verifies required tables/schema and the minimum 2,000-row health threshold, then opens SQLite read-only. A bad mapping or missing database is an explicit build/startup/health failure, not a successful empty dataset. Runtime pages make no outbound network requests.

## Mermaid diagrams

### (a) Level-1 Data Flow Diagram mapped to the three tiers

```mermaid
flowchart LR
    UCS["Bundled UCS Excel snapshot<br/>and versioned field mapping"]
    Analyst["Commercial Space<br/>Opportunity Analyst"]
    Browser["Browser"]

    subgraph Build["Build time — Data tier"]
        P1["1.0 Ingest Static UCS"]
        DB[("Local SQLite<br/>data/space.db")]
        UCS -->|"records, headers, provenance"| P1
        P1 -->|"validated records + dataset metadata"| DB
    end

    subgraph Presentation["Presentation tier"]
        P4["4.0 Render Interactive Plotly Views<br/>& Entity Profiles"]
    end

    subgraph Logic["Logic tier"]
        P2["2.0 Filter & Aggregate"]
        P3["3.0 Diagnose Market Gaps<br/>& Rank Recommendations"]
    end

    Analyst -->|"filter, sort, page, profile request"| Browser
    Browser -->|"HTTP request + validated filter state"| P2
    DB -->|"read-only satellite rows + metadata"| P2
    P2 -->|"filtered records, denominators,<br/>unknown counts, aggregates"| P3
    P2 -->|"browse results and profile facts"| P4
    P3 -->|"ranked candidates, fired rules,<br/>rationale and disclaimers"| P4
    P4 -->|"HTML, Plotly view, accessible table/text"| Browser
    Browser -->|"results and evidence for review"| Analyst
```

The UCS-to-database flow is a Docker **build-time** flow, not a web request. Runtime reads from the database are read-only.

### (b) UML Use Case Diagram

```mermaid
flowchart LR
    Analyst["Actor<br/>Commercial Space Opportunity Analyst"]

    subgraph System["Space Opportunity Finder"]
        UC1(["UC1 Browse & Filter Satellites"])
        UC2(["UC2 Explore Multidimensional Opportunity Dashboard"])
        UC3(["UC3 Inspect Ranked Market-Entry Recommendations &amp; Rules"])
        UC4(["UC4 View Launch Vehicle / Operator / Satellite Profiles"])
    end

    Analyst --> UC1
    Analyst --> UC2
    Analyst --> UC3
    Analyst --> UC4
```

### (c) UML Sequence Diagram: filter a commercial niche and inspect a recommendation

```mermaid
sequenceDiagram
    actor Analyst as Commercial Space Opportunity Analyst
    participant Browser
    participant Flask as Flask + Jinja
    participant Validator as Input Validation
    participant Query as Query / Aggregation
    participant Engine as R1.5 Opportunity Engine
    participant DB as Read-only SQLite

    Analyst->>Browser: Set mass 50–200 kg, Users=Commercial, open recommendations
    Browser->>Flask: GET dashboard with filter parameters
    Flask->>Validator: Validate numeric bounds and filter names
    alt Invalid numeric mass input
        Validator-->>Flask: Validation error (e.g., nonnumeric lower bound)
        Flask-->>Browser: Friendly field error, preserve input, no traceback
        Browser-->>Analyst: Show correction prompt - do not run aggregation
    else Valid filter input
        Validator-->>Flask: Normalized inclusive 50–200 kg filter
        Flask->>Query: Apply validated filters and pagination
        Query->>DB: Read matching rows and metadata
        DB-->>Query: Rows, including NULL values
        Query->>Query: Calculate counts, denominators, provider/country/site coverage, and unknowns
        Query-->>Flask: Results and aggregate evidence
        Flask->>Engine: Diagnose commercial mass/orbit/purpose candidates from aggregates
        Engine->>Engine: Apply visible thresholds and deterministic ranking
        Engine-->>Flask: Ranked candidates, rule outcomes, rationale, limitations
        Flask-->>Browser: Render Plotly views, accessible table, filters, profiles/links
        Analyst->>Browser: Select a ranked recommendation
        Browser->>Flask: Request recommendation detail and evidence filters
        Flask-->>Browser: Render measures, denominators, unknowns, fired rules, and limitations
        Note over Browser,Flask: State snapshot as of 1 May 2023, no UCS launch cost or financial forecast
        Browser-->>Analyst: Show evidence and follow-up limits
    end
```

## Cross-cutting design constraints

- User-facing filter and sort names must map only to the audited UCS headers. The mass input maps to raw `Launch Mass (kg.)`; Satellite Name maps to `Name of Satellite, Alternate Names`.
- Store absent/invalid mass and launch dates as `NULL`; never substitute zero. Exclude unknowns from denominators that require known values and show their counts.
- Use `Country of Operator/Owner` for operator-country analysis only. `Launch Site` is a source label, not a site-country mapping.
- Keep all R1.5 threshold values, denominators, ordering rules, and unknown treatment visible as configurable product assumptions.
- Attributions must identify UCS and the `1 May 2023` snapshot; explain that launch cost is not in the dataset and recommendations are not financial forecasts.
- Plotly JavaScript MUST be bundled/served locally, either by copying `plotly.min.js` from the installed `plotly` package into `app/static/js/` at build time or by using `include_plotlyjs=True`; never load Plotly from an external CDN. This zero-CDN constraint is required for UAT-10 and offline rendering.
- Database read errors and malformed requests are explicit errors. Do not convert either into valid empty metrics or leak stack traces.
