# Consolidated Requirements and Design Modelling Basis

## Purpose

This document triangulates the manual and AI discovery analyses, records assumptions where the source evidence is insufficient, and switches to deductive requirements engineering for a **self-contained Python Flask + SQLite web application in Docker**. It uses the static-dataset and no-runtime-scraping constraints supplied for this phase.

## 1. Triangulation: Manual versus AI

### Items captured by the manual notes but missed or underdeveloped in the AI output

- **European launch market fragmentation:** The manual notes capture nationally subsidised launchers in France, the UK, Germany, and Spain competing for grants rather than commercial competitiveness, plus the contrast with the US and India. The AI output mentions Europe being behind and the need to compete, but it does not capture this regional fragmentation as a separate finding.
- **Post-first-launch survival and repeatable cadence:** The manual notes identify that a first orbital flight is not enough and cite Astra and Virgin Orbit as examples of companies needing sustainable production. The AI output discusses launch cadence and reliability generally but does not model the "post-first-launch" survival requirement.
- **Incumbent economics and cadence detail:** The manual notes capture Rocket Lab Electron's $7.5-$8.5M headline cost, approximately $7M COGS, profitability problem, and around 25 flights per year. The AI output captures the $7.5-$8.5M range and cadence concern, but not the COGS or post-launch profitability distinction.
- **Geographic operator concentration:** The manual notes add US dominance, European fragmentation, and emerging hubs such as New Zealand. The AI output mentions European launch constraints but does not add regional concentration or an operator concentration gap.
- **Ecosystem cascade:** The manual notes describe Rocket Lab in New Zealand creating manufacturing talent, supply chains, investor confidence, and follow-on ventures. The AI output does not capture this ecosystem effect.
- **FAA and regulatory shock risk:** The manual notes link FAA/NTSB regulatory scrutiny and the Reno accident to investor withdrawal and company survival. The AI output captures investor hesitation generally but not this FAA/regulatory failure mode.
- **Asteroid-market economics:** The manual notes warn that a hyped multi-trillion-dollar asteroid narrative can ignore terrestrial market economics and oversupply. The AI output does not include this warning.
- **Stakeholder breadth:** The manual notes identify institutional policymakers, investors, venture studios, pre-seed/seed analysts, regulators, and non-space executives. The AI persona is narrower and is centred on constellation procurement.
- **Data-model and testable product context:** The manual notes explicitly connect the app concept to Kaggle launch missions and FAA commercial-space data. The AI output describes software scenarios but does not specify the static dataset sources or how data can be searched and compared.
- **Opportunity-discovery question:** The manual notes propose an actionable Commercial Opportunity Score or market-entry recommendation. The AI output does not define or recommend such a score.

### Items captured by the AI output but missed or underdeveloped in the manual notes

- **Strict evidence citations:** The AI output separately cites interviewee, transcript filename, and line or section for findings and interpretations.
- **Structured inductive interpretation separation:** The AI output labels interpretations and distinguishes them from direct findings.
- **Persona detail:** The AI output specifies Role, Background, Goals, and Frustrations/Hassles for a constellation program and procurement lead.
- **Sommerville and Sawyer scenario structure:** The AI output provides Actor, Context, Trigger, Main Flow, Alternative Flow, and Outcome.
- **MoSCoW and testable acceptance criteria:** The AI output turns the findings into prioritized stories with Given/When/Then-style checks.
- **Insufficient-evidence handling:** The AI output explicitly marks the Guillermo transcript as lacking usable interview evidence.

### Triangulated agreement

Both analyses agree on these core needs:

- Launch access is constrained and predictable cadence is commercially important.
- Headline launch price is insufficient; schedule, integration, orbit, and revenue delay affect total cost.
- Investors need a credible market gap analysis, differentiation evidence, schedule/budget realism, and a path to revenue.
- Small-satellite operators and aerospace founders or investors are important actors.
- The app should reduce strategic uncertainty using structured, evidence-based information rather than unsupported forecasts.

## 2. Assumptions and evidence gaps

The following items cannot be treated as findings until supporting evidence or supplied data is available.

- **Insufficient evidence in transcripts:** The `03_guillermo_sohnlein_sbp101.txt` file contains only a countdown and a brief episode title, not an interview. The venture-studio, outside-talent, black-box, passive-deal-flow, and near-term revenue claims in the manual notes must be labelled as assumptions; they are not transcript findings.
  - **Required assumption to proceed:** For testing, assume a source transcript or directly verifiable text will be supplied and will support those claims.
- **Automatic-speech-recognition corrections:** The manual notes treat "IR in group", "Zia", "right chair", and "evolution atmosphere" as ArianeGroup, Zephyr, rideshare, and Venusian atmosphere. These corrections are helpful but were not independently established in the transcript evidence.
  - **Required assumption to proceed:** Keep transcript quotations verbatim. Use corrected names only as data-label assumptions, not as newly evidenced facts.
- **Exact opportunity-score formula:** Neither transcript nor dataset specification defines thresholds for operator concentration, mission failure rate, minimum annual cadence, or an attractive market gap.
  - **Required assumption to proceed:** Until KPIs are supplied, do not implement a predictive score. Use transparent filters and separate descriptive metrics, clearly marked for stakeholder review.
- **Data field availability:** The user supplied no source files or schema for the static launch dataset.
  - **Required assumption to proceed:** The implementation should accept a versioned seed fixture/CSV, and missing fields must remain visible as "unknown" rather than being fabricated.
- **FAA data scope:** The manual notes discuss FAA records and spaceports, but no FAA dataset or transcript requirement identifies the exact fields or coverage needed.
  - **Required assumption to proceed:** Treat FAA fields as optional dataset columns. No FAA/regulatory conclusions are produced unless matching static data is actually supplied.
- **Exact 50-200 kg software boundary:** The transcript supports this as a market range under discussion, not a universal rule for every launch opportunity.
  - **Required assumption to proceed:** Implement the range as a configurable filter default, not as an immutable classification of all market opportunities.
- **Quantitative UI thresholds:** The transcript does not specify response times, page sizes, chart defaults, or screen layouts.
  - **Required assumption to proceed:** Use an accessible responsive table-and-filter interface and a lightweight chart; select exact values as engineering defaults during design.

## 3. Deductive constraints R1-R5

### R1 - Self-contained Flask/SQLite runtime

**Description:** The system shall run as a Dockerized, server-rendered Python Flask application backed by SQLite, with static seed data bundled or mounted read-only before startup.

**Constraints:**
- No live scraping, external API call, external analytics service, or internet dependency is permitted during normal runtime.
- SQLite is the default and only application data store.
- The application shall expose no write-oriented product workflow unless it is local, bounded, and documented; source records shall remain static.
- Flask routes shall use server-side templates or a small API returning JSON for data-backed views.

**Design stories:**
- **R1-US1 Must:** As a user, I want to open the app in a container at a documented local address so that I can browse the static dataset without external services.
- **Acceptance:**
  - Given a Docker build using the supplied Docker configuration, when the container starts, then HTTP port 5000 is bound or mapped to the host.
  - Given no internet connection, when the home page is requested, then the application renders from bundled/static SQLite data.
- **R1-US2 Should:** As a maintainer, I want a health endpoint so that container orchestration can confirm the app is responsive.
- **Acceptance:**
  - A health request returns an HTTP 200 only when Flask can open the SQLite database.
  - A database failure is returned as unhealthy rather than represented as an empty dataset.

### R2 - Static dataset and scale

**Description:** The deployed application shall contain at least 2,000 launch or opportunity records and remain responsive for local/interactive filtering.

**Constraints:**
- Data sources shall be preprocessed before runtime; the app shall not scrape or transform live feeds.
- SQLite seed import shall be repeatable and deterministic for the same source archive.
- The schema shall support historical mission/launch records and common dimensions such as date, operator, vehicle, country/region, orbit, payload, outcome, and source note; optional fields shall remain nullable.
- The app shall paginate large result sets and shall not load the full table into every request.

**Design stories:**
- **R2-US1 Must:** As a market researcher, I want to view at least 2,000 static records so that I can analyse launch patterns at meaningful scale.
- **Acceptance:**
  - An automated import check reports at least 2,000 imported records.
  - The UI reports the total and filtered record count.
- **R2-US2 Must:** As a market researcher, I want pagination and server-side filtering so that large result sets remain usable.
- **Acceptance:**
  - A filtered request returns only matching records plus stable pagination metadata.
  - Changing a filter resets to the first page.
- **R2-US3 Should:** As a researcher, I want to sort and filter by the available columns so that I can compare operators, regions, vehicles, outcomes, years, and known payload or orbit fields.
- **Acceptance:**
  - Supported sort/filter controls correspond only to real database columns.
  - Missing or unknown values are displayed and are not silently interpreted as success, failure, or market fit.

### R3 - Offline reproducibility and Docker deployment

**Description:** A clean build on a Docker host shall reproduce the application and seed data without runtime network access.

**Constraints:**
- The Docker image shall pin a suitable Python base image and package versions in a lock or equivalent reproducible mechanism.
- The image/build process shall not depend on runtime package downloads.
- The SQLite database shall be generated or copied into the image/container before serving traffic.
- Container configuration shall use environment variables only for non-secret runtime settings such as host, port, database path, and pagination size.
- The app shall be runnable with a documented single-container command or Compose configuration.

**Design stories:**
- **R3-US1 Must:** As a deployer, I want one documented container workflow so that I can start the app locally or on a private host.
- **Acceptance:**
  - A clean environment can build and start the app using the documented Docker command.
  - The documented command exposes the web interface on the host.
- **R3-US2 Must:** As a deployer, I want rebuilds to preserve the same seed dataset and application version.
- **Acceptance:**
  - Rebuilding from the same source archive and image lock produces the same record count and schema.
  - The UI or build output identifies the dataset and application versions.
- **R3-US3 Should:** As a maintainer, I want startup to verify schema, row count, and required indices.
- **Acceptance:**
  - Startup fails clearly if required tables or minimum row count are absent.
  - Startup logs do not silently substitute an empty or unrelated database.

### R4 - Data quality, provenance, and uncertainty

**Description:** The app shall preserve source provenance and uncertainty for every static record and derived descriptive metric.

**Constraints:**
- Displayed records shall retain source name, source record identifier or row reference, import date, and data-as-of date where available.
- Unknown values shall be stored and displayed as unknown, rather than being converted to zero or guessed.
- Derived metrics such as operator count, success rate, launch cadence, or regional concentration shall state the filtered population and record-coverage denominator.
- No commercial opportunity, licence status, or market score shall be shown unless based on supplied, visible source fields.
- An evidence/assumption indicator shall distinguish transcript-derived findings from dataset-derived observations.

**Design stories:**
- **R4-US1 Must:** As a user, I want each result to show its source and coverage so that I can assess whether a comparison is reliable.
- **Acceptance:**
  - A record detail view shows source metadata and available source identifiers.
  - Unknown outcome or payload fields are labelled unknown.
- **R4-US2 Must:** As a market analyst, I want summary metrics to disclose the records included and missing values.
- **Acceptance:**
  - Each summary states the filtered record count and missing-data count.
  - Success-rate and concentration calculations exclude unknown or ineligible values and state the denominator.
- **R4-US3 Should:** As a market analyst, I want to distinguish evidence from assumptions.
- **Acceptance:**
  - The interface supports an evidence label of transcript, static dataset, or assumption.
  - Assumptions are displayed with an explicit assumption notice and are not styled as verified findings.

### R5 - Usability, security, and maintainability

**Description:** The app shall provide a small, accessible, maintainable interface for filtering, comparing, and reviewing static market data without adding an unjustified external-service or authentication dependency.

**Constraints:**
- The interface shall use semantic HTML, keyboard-accessible controls, visible labels, and responsive layouts.
- Application logs shall avoid secrets and must not emit full payload or personal information.
- SQLite shall use parameterised queries and write access shall be restricted to controlled seed/import operations.
- The app shall not implement accounts, live scraping, or public submission workflows unless separately approved.
- Configuration, schema migration, import, test, and Docker operations shall be documented in the repository.

**Design stories:**
- **R5-US1 Must:** As a keyboard user, I want to navigate filters and results without requiring pointer-only interaction.
- **Acceptance:**
  - Filter controls and pagination are reachable and operable by keyboard.
  - Controls expose visible labels and status changes are available to assistive technology.
- **R5-US2 Must:** As a maintainer, I want a reproducible import and test workflow.
- **Acceptance:**
  - Import, migration, and smoke-test commands are documented.
  - Automated tests cover startup, a 2,000+ record seed, filtering, missing values, pagination, and the health endpoint.
- **R5-US3 Should:** As a deployer, I want secure default runtime behaviour.
- **Acceptance:**
  - The app runs as a non-root container process.
  - SQLite is opened in read-only mode after seed initialisation.
  - No credentials or API tokens are required for normal operation.
