# Consolidated Requirements and Design Modelling Basis

## Purpose

This document triangulates the manual and AI discovery analyses and converts the resulting needs into deductive requirements for a self-contained Python Flask + SQLite web application in Docker. It uses the UCS Satellite Database, static data only, no live scraping, and no runtime API calls.

## 1. Inductive baseline triangulated across all three interviews

### 1.1 Top recurring commercial pain points

1. **Launch access and predictable deployment timing are constrained.** Small-satellite operators need suitable launch options, target-orbit access, and cadence. Maximin describes launch constraints, rideshare delays, and the value of prompt constellation deployment. `01_stan_maximin_latitude.txt`, lines 4, 12, and 24.
2. **Commercial gaps are difficult to discover and validate.** Söhnlein describes opportunities with no suitable team or approach and the difficulty of seeing them from outside the sector; D'Angelo calls for evidence of a real market, unmet need, low competition, and differentiation. `03_guillermo_sohnlein_sbp101.txt`, lines 99, 102, and 109; `02_michael_dangelo_phantom_space.txt`, lines 151 and 181.
3. **A long-term vision needs a credible near-term path to revenue.** Söhnlein emphasizes a realistic near-term business model and technology roadmap; D'Angelo emphasizes credible risks, time, resources, and the path from development to revenue and profit. `03_guillermo_sohnlein_sbp101.txt`, lines 42 and 54; `02_michael_dangelo_phantom_space.txt`, lines 177-183.
4. **Headline launch price is not the full commercial cost of reaching orbit.** Waiting, early shipment, integration, wrong-orbit performance, and revenue delay matter alongside the stated price. `01_stan_maximin_latitude.txt`, line 12.

### 1.2 Target Software Design Persona

**Commercial Space Opportunity Analyst**

- **Role:** Venture-studio, investment, or launch-strategy analyst assessing commercial satellite demand and possible market-entry gaps.
- **Background:** Needs to interpret a specialized space market for a venture team, investor, founder, or launch operator; may also evaluate specific constellation deployment needs. `03_guillermo_sohnlein_sbp101.txt`, lines 90 and 109; `02_michael_dangelo_phantom_space.txt`, lines 151 and 177; `01_stan_maximin_latitude.txt`, lines 20 and 24.
- **Goals:** Find commercial niches that fit an investment or business thesis, assess whether existing teams and approaches serve them, and trace recommendations to observable demand, provider concentration, and regional evidence. For a constellation case, assess mass, orbit, schedule, and launch fit.
- **Frustrations/Hassles:** The space sector is a “black box” to experienced people entering from other industries; gaps and suitable teams can be hard to identify; long-term visions need near-term commercial steps; and launch access, orbit, and timing can constrain deployment. `03_guillermo_sohnlein_sbp101.txt`, lines 42, 54, 99, and 109; `01_stan_maximin_latitude.txt`, lines 4 and 24.

### 1.3 Software Design Scenarios

**Scenario 1: Compare constellation launch options**

- **Actor:** Commercial Space Opportunity Analyst.
- **Context:** The operator has 10-20 satellites of about 200 kg and needs deployment to specific orbital planes for Earth-observation or remote-sensing use. `01_stan_maximin_latitude.txt`, line 24.
- **Trigger:** Existing rideshare or launch schedules cannot meet the desired orbit or deployment period.
- **Main Flow:** Enter satellite count, mass, target orbit or orbital plane, and deployment period; compare matching options by fit, orbit, availability, and schedule-related costs; show known vehicle qualification or launch status.
- **Alternative Flow:** If no option meets the requirements, narrow the closest available orbital plan or return a no-match result identifying the unmet constraint.
- **Outcome:** The actor selects or excludes an option based on vehicle fit, orbit, timing, and available commercial factors rather than headline price alone.

**Scenario 2: Prepare evidence for an aerospace investment or market decision**

- **Actor:** Commercial Space Opportunity Analyst with a venture-studio, investment, or launch-strategy team.
- **Context:** A startup must explain market need, competitor concentration, development maturity, schedule and resources, risks, and the path to revenue and profit. `02_michael_dangelo_phantom_space.txt`, lines 177-183.
- **Trigger:** The team must decide whether to request investment or present a funding case.
- **Main Flow:** Record the market, competitors, customer need, timing, remaining work, resources, risks, revenue, and profit evidence; let a reviewer identify missing or unsupported information.
- **Alternative Flow:** Mark missing customer, competitor, schedule, or resource evidence as incomplete.
- **Outcome:** The reviewer receives a traceable market-readiness case rather than an unsupported forecast.

## 2. Triangulation: Manual versus AI

### Items captured by the manual notes but missed or underdeveloped in the AI output

- European market fragmentation and the contrast between subsidised European launch efforts and the US domestic market.
- Post-first-launch survival and the need for repeatable production cadence.
- Incumbent cost, cadence, and profitability detail.
- Geographic operator concentration and the ecosystem-cascade effect.
- Regulatory and safety shock risk.
- Asteroid-market economics and the oversupply risk of a highly hyped narrative.
- A wider stakeholder set, particularly policymakers and regulators; the AI output focuses mainly on analyst, founder, investor, and venture-studio needs.
- A static-data product context for comparing launch vehicles, regions, satellite mass, orbits, purposes, and operator concentration.
- The idea of translating descriptive data into a clearly labelled market-gap view or market-entry recommendation.

### Items captured by the AI output but missed or underdeveloped in the manual notes

- Transcript, interviewee, and line-level evidence citations.
- Explicit separation of direct findings and interpretations.
- The Role, Background, Goals, and Frustrations/Hassles persona structure.
- Actor, Context, Trigger, Main Flow, Alternative Flow, and Outcome scenarios.
- MoSCoW priorities and testable acceptance criteria.
- Transcript-level citations and a structured scenario/acceptance-criteria treatment of findings that the manual notes also identify, including Söhnlein's venture-studio opportunity search and near-term-roadmap need.

### Triangulated agreement

- Launch access and predictable cadence are commercially important.
- Schedule, integration, orbit, and deployment delay affect commercial decisions.
- Investors need credible market evidence, differentiation, schedule realism, and a path to revenue.
- Small-satellite operators and aerospace founders or investors are important actors.
- The app should reduce uncertainty through structured, evidence-based static data.
- Söhnlein's full transcript is available and has been analysed alongside Maximin's and D'Angelo's. His venture-studio and near-term-roadmap findings are transcript-supported, not assumptions.
- All three interviews treat launch/space transportation as an important enabler or constraint for commercial space: Maximin describes access, orbit, and cadence constraints; D'Angelo discusses the launch ecosystem and commercialization risks; Söhnlein identifies reliable, high-cadence transportation as foundational to other space markets. `01_stan_maximin_latitude.txt`, lines 4 and 24; `02_michael_dangelo_phantom_space.txt`, lines 151 and 177; `03_guillermo_sohnlein_sbp101.txt`, lines 11 and 54.
- Maximin specifically describes schedule, integration, orbit, and deployment-delay trade-offs. The other interviews support broader market and venture analysis, but do not independently establish those launch-cost details.
- D'Angelo and Söhnlein both support credible gap discovery: D'Angelo emphasizes existing/probable demand, low competition, and differentiation; Söhnlein emphasizes finding opportunities with no suitable team or approach. Neither interview supplies quantitative thresholds for identifying such gaps.
- The three interviews inform different, complementary actors: satellite operators and launch providers (Maximin), founders and investors (D'Angelo), and venture studios, investors, and experienced non-space executives (Söhnlein).
- UCS can quantify observed satellite-record demand, purpose, provider concentration, and operator/launch geography. It cannot establish current launch capacity, unserved customer intent, team quality, launch price, or future profitability; results must be presented as evidence-backed indicators rather than verified market facts or forecasts.

## 3. Data Scope and Assumptions

- The primary dataset is the **UCS Satellite Database**. The manual notes specify approximately **7,560 active satellites**, with the dataset paused as of **1 May 2023**.
- The data is treated as a static snapshot; the application shall not fetch or update UCS records at runtime.
- Data-bearing fields used by the application are:
  - `Launch Mass (kg)`
  - `Class of Orbit`
  - `Type of Orbit`
  - `Users`
  - `Purpose`
  - `Launch Vehicle`
  - `Launch Site`
  - `Operator/Owner`
  - `Country of Operator/Owner`
  - `Date of Launch`
- **Assumption:** `Launch Mass (kg)` and `Date of Launch` may contain missing or inconsistent values. The app shall label unknown values and exclude unknown values from calculations rather than guess or zero-fill them.
- **Assumption:** UCS includes no direct launch-cost field. The app shall not present launch price as a UCS-derived metric.
- Commercial opportunity is therefore measured with transparent proxy metrics: 50-200 kg mass-class demand, launch-provider concentration, launch-site and operator regional gaps, commercial share by `Users`, purpose mix, and growth trends by `Date of Launch`.
- The 50-200 kg range is a configurable analysis default derived from interview context, not a universal rule. UCS counts are evidence of observed satellite records, not a direct measure of total addressable demand, available launch capacity, or unmet customer intent.
- A market-entry recommendation is a transparent rule-based interpretation of descriptive UCS proxy metrics, not a black-box financial forecast, proof that a niche is underserved, or an investment recommendation. UCS has no direct launch-cost field; no launch cost, revenue, profitability, or investment return may be inferred from it.
- The UCS snapshot is limited to records available when it was paused. Launches and satellite data after 1 May 2023 are outside scope.
- The UCS licence permits use with attribution; the app shall display a data source/attribution notice and preserve source provenance.

## 4. Assumptions and Evidence Gaps

- **Evidence status:** The full transcript `03_guillermo_sohnlein_sbp101.txt` has been analysed. Its venture-studio search for uncovered opportunities, outside-talent “black box,” and near-term business-model/roadmap findings are transcript-supported. Claims about market size, whether a specific niche is actually underserved, and whether a venture would succeed remain unverified by the interviews and UCS snapshot.
- **Required assumption to proceed:** Label transcript-derived findings, UCS-derived measurements, and product assumptions separately. Do not present assumptions or proxy measures as verified findings.
- **Automatic-speech-recognition corrections:** ArianeGroup, Zephyr, rideshare, and Venusian atmosphere may be intended corrections, but the transcript remains the source of verbatim quotations.
- **Required assumption to proceed:** Keep transcript quotations verbatim. Use corrected entity names only in data labels or explanatory text, never as a substitute for a quotation.
- **Recommendation thresholds:** None of the interviews defines numeric thresholds or weights for demand volume, concentration, regional gaps, or an attractive market-entry opportunity.
- **Required assumption to proceed:** R1.5 must use explicit, documented, user-visible rules and assumptions. It may rank evidence-based opportunities, but must not imply predictive certainty, invent thresholds as interview findings, or present a financial forecast.
- **Data schema:** The source CSV or export may vary in column naming or formatting.
- **Required assumption to proceed:** Define a versioned import mapping for the listed UCS fields and reject unsupported or missing required schema fields with a clear error.

## 5. Requirements R1-R5

### R1 - Functional core

#### R1.1 Static dataset ingestion and record browsing

**Description:** The system shall import a versioned UCS snapshot into SQLite and provide a browsable record view.

- **R1.1-US1 Must:** As a market researcher, I want to browse UCS records so that I can inspect the static satellite population.
  - **Acceptance:** Given a successful import of at least 2,000 records, the index returns a page of records and reports the total and filtered counts.
  - **Acceptance:** A record detail shows the listed UCS fields and labels missing values as unknown.
- **R1.1-US2 Must:** As a maintainer, I want deterministic seed import so that rebuilds preserve the snapshot.
  - **Acceptance:** Importing the same source file and version produces the same schema and record count.
  - **Acceptance:** Import errors identify the missing or incompatible UCS field mapping.

#### R1.2 Small-satellite mass filtering

**Description:** The system shall identify the 50-200 kg small-satellite niche and permit configurable mass-range analysis.

- **R1.2-US1 Must:** As a launch strategist, I want to filter by `Launch Mass (kg)` so that I can isolate the 50-200 kg default niche.
  - **Acceptance:** The default range is 50-200 kg inclusive and can be changed in the filter controls.
  - **Acceptance:** Records with unknown, negative, or nonnumeric mass values are excluded from the niche calculation and counted as missing.
- **R1.2-US2 Should:** As a market researcher, I want mass ranges alongside orbit and purpose so that I can inspect satellite niches.
  - **Acceptance:** The filter combines mass, orbit, purpose, user type, region, operator, and launch vehicle using AND semantics.

#### R1.3 Orbit, purpose, and user analysis

**Description:** The system shall filter and aggregate records by orbit class/type, purpose, and commercial/government/military user type.

- **R1.3-US1 Must:** As a market-entry analyst, I want to compare 50-200 kg satellites by `Class of Orbit` and `Type of Orbit` so that I can identify orbit-specific demand.
  - **Acceptance:** Results retain separate class and type values and do not merge values that are explicitly different.
  - **Acceptance:** Unknown orbit values remain visible and are excluded from orbit totals with a missing-value count.
- **R1.3-US2 Must:** As a venture analyst, I want to compare `Users` and `Purpose` so that I can distinguish commercial from government or military demand.
  - **Acceptance:** `Users` and `Purpose` show the source values or a combined value if the source contains a multi-category field.
  - **Acceptance:** The commercial-share denominator is the matching population with known `Users` values.

#### R1.4 Provider, site, and regional concentration

**Description:** The system shall aggregate `Launch Vehicle`, `Launch Site`, `Operator/Owner`, and `Country of Operator/Owner` to expose concentration and regional gaps.

- **R1.4-US1 Must:** As a launch strategist, I want to rank launch vehicles and launch sites for a filtered population.
  - **Acceptance:** Ranking shows record count and percentage of known values for each vehicle or site.
  - **Acceptance:** Unknown vehicles and sites are reported separately and excluded from the ranking denominator unless explicitly included.
- **R1.4-US2 Must:** As a market analyst, I want operator and country concentration views.
  - **Acceptance:** Operator and country views show names, counts, and shares for the current filter.
  - **Acceptance:** Regional summaries use `Country of Operator/Owner` only and do not infer an owner country from launch site or company name.
- **R1.4-US3 Should:** As a market-entry analyst, I want to track commercial growth trends by `Date of Launch`.
  - **Acceptance:** Annual counts use valid launch dates and state the number of unknown launch dates.
  - **Acceptance:** Growth metrics include the visible date range and do not extrapolate beyond 1 May 2023.

#### R1.5 Transparent Rule-Based Market Opportunity & Entry Recommendation Engine

**Description:** The system shall diagnose candidate underserved commercial niches and produce ranked Market-Entry Recommendations using explicit, user-visible rules over UCS-derived proxy measures. This is a transparent decision-support feature, not a black-box financial forecast. UCS contains no direct launch-cost field, so recommendations shall not estimate or imply launch cost, revenue, profitability, or investment return.

- **R1.5-US1 Must:** As a venture-studio or investment analyst, I want ranked Market-Entry Recommendations for commercial mass/orbit/purpose niches so that I can prioritize gaps for further validation.
  - **Acceptance:** Each candidate niche reports its matching satellite-record volume, commercial share and denominator, relevant launch-provider concentration (including Top-2 share and/or HHI where data permits), and available operator-country and launch-site/regional coverage.
  - **Acceptance:** The engine applies documented rules to those measures, such as qualifying commercial demand volume, high provider concentration, and commercial demand in a region with limited observed operator or launch-site coverage.
  - **Acceptance:** The ranked list states the applied rule outcomes and rank rationale in plain English, with links or filters to the underlying records and aggregates.
- **R1.5-US2 Must:** As an analyst reviewing a recommendation, I want to inspect its logic and assumptions so that I can distinguish measured evidence from interpretation.
  - **Acceptance:** The UI or accompanying documentation exposes each threshold, ranking/precedence rule, denominator, missing-data treatment, and assumption used; thresholds are explicitly labelled as product assumptions, not interview-derived facts.
  - **Acceptance:** Missing or insufficient evidence is shown as unknown/requires verification and cannot count as evidence of an underserved gap.
  - **Acceptance:** Recommendations describe UCS-record patterns as proxies and do not claim that a niche is definitively underserved, that launch capacity is available, or that a venture is financially viable.
- **R1.5-US3 Must:** As an analyst, I want to understand the limits of each recommendation so that I can plan follow-up research.
  - **Acceptance:** Each recommendation states that UCS is a static snapshot through 1 May 2023 and that no direct launch costs, customer intent, current capacity, team coverage, or post-snapshot activity are measured.
  - **Acceptance:** No output is called a financial forecast, and no launch cost, revenue, or return is calculated from UCS fields.

### R2 - Browser interaction

**Description:** The web interface shall support server-side pagination, filtering, sorting, record details, and shareable filter state.

- **R2-US1 Must:** As a researcher, I want paginated UCS results so that large result sets remain usable.
  - **Acceptance:** Results use server-side pagination and show page, page size, total, and filtered count.
  - **Acceptance:** Changing a filter resets to the first page.
- **R2-US2 Must:** As a researcher, I want sort and filter controls for the listed UCS fields.
  - **Acceptance:** Filter and sort names correspond only to real UCS import columns.
  - **Acceptance:** Invalid or unknown filter values are preserved visibly or produce a clear no-results state.
- **R2-US3 Should:** As a researcher, I want to copy or revisit the current filter state.
  - **Acceptance:** Supported filters are represented in the page URL or browser state without storing personal data.
  - **Acceptance:** Reloading a valid filter link reconstructs the same result set.

### R3 - Flask, SQLite, and Docker environment

**Description:** The system shall run offline as a self-contained Dockerized Flask application backed by a local, read-only SQLite database.

- **R3-US1 Must:** As a deployer, I want a single self-contained Dockerfile and simple build/run commands.
  - **Acceptance:** The image builds with `docker build -t <name> .` and runs with `docker run -p 5000:5000 <name>`; the Flask application listens on port 5000.
  - **Acceptance:** The application renders without internet access and makes zero runtime network/API calls.
- **R3-US2 Must:** As a deployer, I want the static UCS dataset available in a read-only local database.
  - **Acceptance:** The Dockerfile ingests the bundled static UCS dataset into SQLite at image build time, before Flask serves traffic.
  - **Acceptance:** The running application opens the SQLite database read-only; it does not require a runtime import, network access, or database maintenance workflow.
- **R3-US3 Should:** As a maintainer, I want startup and database-health checks.
  - **Acceptance:** A health route returns HTTP 200 only when required tables, schema, and a minimum 2,000-record count are available.
  - **Acceptance:** Missing database content or schema returns a clear unhealthy result.
- **R3-US4 Should:** As a deployer, I want reproducible dependencies.
  - **Acceptance:** The Docker image pins a Python base and dependencies with a lock or equivalent reproducible mechanism.
  - **Acceptance:** Normal startup does not download packages or dataset updates.

### R4 - Usability, multidimensional visualisation, and detail profiles

**Description:** The interface shall present UCS metrics accessibly, make assumptions and missing data visible, and support interactive multidimensional analysis and entity-level detail.

- **R4-US1 Must:** As a user, I want accessible filter and result controls.
  - **Acceptance:** Controls use semantic HTML, visible labels, keyboard operation, and visible focus.
  - **Acceptance:** Tables and charts expose text alternatives or tabular equivalents.
- **R4-US2 Must:** As a market analyst, I want counts, shares, and concentration charts with coverage notes.
  - **Acceptance:** Each chart states the active filters, known-value count, and unknown-value count.
  - **Acceptance:** Percentages use only matching records with known values and are labelled by denominator.
- **R4-US3 Must:** As a market-entry analyst, I want interactive multidimensional visualisations so that I can explore demand and concentration together.
  - **Acceptance:** The application embeds interactive Plotly charts in Flask templates, including at least one multidimensional view combining mass range, orbit and/or purpose, commercial share, and launch-provider concentration.
  - **Acceptance:** Charts respond to the active filters and expose their measures, denominators, unknown counts, and relevant assumptions; accessible text or tabular equivalents are available.
- **R4-US4 Must:** As a researcher, I want dedicated entity profiles for launch vehicles and operators so that I can inspect their associated satellite records and market context.
  - **Acceptance:** Launch-vehicle and operator profile/detail views show available UCS attributes, counts/shares, applicable concentration or regional context, associated records, and unknown values without inferring missing facts.
- **R4-US5 Must:** As a user, I want source attribution and the UCS snapshot date.
  - **Acceptance:** The interface identifies UCS and states “as of 1 May 2023”.
  - **Acceptance:** The interface explains that direct launch cost is not included in UCS and recommendations are not financial forecasts.
- **R4-US6 Must:** As a researcher, I want an individual satellite record detail view.
  - **Acceptance:** The detail view shows all available listed UCS fields and source provenance.
  - **Acceptance:** It does not infer missing purpose, orbit, user, operator, or launch-site values.

### R5 - Validation and error handling

**Description:** The system shall validate imports, filter values, calculations, and runtime data failures explicitly.

- **R5-US1 Must:** As a maintainer, I want schema validation during import.
  - **Acceptance:** Required UCS field mappings are checked before records are committed.
  - **Acceptance:** Invalid rows are counted and reported by field and reason.
- **R5-US2 Must:** As a user, I want clear no-result and unknown-value states.
  - **Acceptance:** Zero matching records produce a no-results page, not fabricated summary metrics.
  - **Acceptance:** Unknown launch mass, orbit, purpose, user, vehicle, site, owner, country, or launch date is not converted to zero.
- **R5-US3 Must:** As a user, I want database and server failures to be explicit.
  - **Acceptance:** Database read failure returns an error state or HTTP 5xx and is not represented as a valid empty dataset.
  - **Acceptance:** Invalid routes and malformed filters return clear 404 or 400 responses without exposing stack traces.
- **R5-US4 Must:** As a maintainer, I want automated validation.
  - **Acceptance:** Tests cover 2,000+ seed records, import mapping, filtering, missing values, pagination, health, and Docker startup.
  - **Acceptance:** Tests verify that no runtime HTTP call or live scraping dependency is made.
