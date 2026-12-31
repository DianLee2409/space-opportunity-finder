# AI Elicitation

## Scope and evidence treatment

The findings below are grounded only in the three interview transcripts under `discovery/transcripts/`.

- **Insufficient evidence in transcripts** for Guillermo Sohnlein / SBP101: the transcript contains only a launch countdown and a brief episode title, not an interview with actionable stakeholder evidence. No findings are attributed to Guillermo.
- No claims are based on `discovery/manual_notes.md`, outside sources, or unstated assumptions.

## 1. Top 3 recurring commercial pain points or underserved market gaps

### 1. Launch access and predictable deployment timing are constrained

**Finding:** The market has too few practical launch options for operators that need a dedicated, correctly targeted launch on a predictable cadence. This is a direct commercial constraint for small-satellite and constellation operators.

- Stanislas Maximin: “launch is very much constrained” on small satellites. `01_stan_maximin_latitude.txt`, line 4.
- Stanislas Maximin: “I can literally deploy your constellation in 10 weeks” is presented as an advantage, while rideshare and launch constraints increase waiting and delay constellation deployment. `01_stan_maximin_latitude.txt`, line 12.
- Stanislas Maximin: A Planet Labs-style customer “buy[s] every launch vehicle possible” and wants a flight “as soon as possible”; for an unnamed 200 kg constellation customer, the right place per satellite matters and rideshare cannot efficiently support major plan changes. `01_stan_maximin_latitude.txt`, line 24.
- Stanislas Maximin: Launch constraints caused earlier satellite generations to optimize for the limited orbit available rather than the desired coverage. `01_stan_maximin_latitude.txt`, line 22.

**Interpretation:** There is a market gap for visible, dedicated launch availability that can match satellite mass, orbit, and deployment timing. This is an interpretation of the direct statements above, not a claim about a particular solution.

### 2. Direct launch price does not capture the full cost of reaching the right orbit

**Finding:** Potential customers need to account for waiting, integration, wrong-orbit performance loss, and lost revenue—not only the published vehicle price.

- Stanislas Maximin: “the total cost of orbit … is what matters” because a constellation is an asset that should begin generating revenue quickly. `01_stan_maximin_latitude.txt`, line 12.
- Stanislas Maximin: Waiting for rideshare launches, shipping satellites early for integration, and getting into the wrong orbit can make rideshare “40% to two times more expensive” than dedicated flights overall. `01_stan_maximin_latitude.txt`, line 12.
- Stanislas Maximin: Customers want a cheap-enough rocket and service, but also fast launches and frequent flights so they can deploy constellations. `01_stan_maximin_latitude.txt`, line 1.
- Michael D'Angelo: Commercial space activities “run long” in both schedule and budget. `02_michael_dangelo_phantom_space.txt`, line 115.

**Interpretation:** A comparison limited to a launch price can understate or obscure the commercial trade-off. This interpretation is supported only by the cost factors named above.

### 3. Commercialization support and credible investment evidence are missing or difficult to assemble

**Finding:** Startups face investor hesitation and repeated funding needs when market evidence, development uncertainty, and the path to revenue and profit are not clear.

- Michael D'Angelo: The Rocket Racing League lost committed investors after the accident and regulatory pause and eventually lacked enough capital to sustain operations. `02_michael_dangelo_phantom_space.txt`, line 97.
- Michael D'Angelo: Entrepreneurs need “understanding the market” and “the true unmet market need”; those qualities make ventures easier to invest in. `02_michael_dangelo_phantom_space.txt`, line 151.
- Michael D'Angelo: A credible “gap analysis” must characterize risks and the time and resources needed to reach a market-ready product and ultimately revenue and profit. `02_michael_dangelo_phantom_space.txt`, line 177.
- Stanislas Maximin: Latitude initially received little belief and had to work from limited own funds and a small experience base before stakeholders took its new launch approach seriously. `01_stan_maximin_latitude.txt`, lines 7-8.

**Interpretation:** Evidence that customers, market timing, differentiation, schedule, and funding need are understood is a key unmet commercial-enablement gap, especially for aerospace ventures seeking investment.

## 2. Target Software Design Persona

### Persona: Constellation Program and Procurement Lead

- **Role:** Commercial or program lead responsible for selecting and scheduling launch capacity for a constellation. The transcript evidence names Earth-observation/remotesensing operators and Planet Labs-style constellation customers. `01_stan_maximin_latitude.txt`, lines 22-24.
- **Background:** Works in a small-satellite or constellation program using satellites in the approximately 50-200 kg range and plans deployment across one or more orbital planes. `01_stan_maximin_latitude.txt`, lines 4, 20, and 24.
- **Goals:**
  - Reach the required orbit and orbital plane as soon as possible. `01_stan_maximin_latitude.txt`, lines 4 and 24.
  - Deploy satellites rapidly enough to generate revenue quickly. `01_stan_maximin_latitude.txt`, line 12.
  - Obtain enough capacity and an appropriate fairing for the operator's satellites. `01_stan_maximin_latitude.txt`, line 10.
  - Compare launch price with waiting, integration, wrong-orbit, and opportunity costs. `01_stan_maximin_latitude.txt`, line 12.
- **Frustrations/Hassles:**
  - Launch is constrained, and practical options are limited. `01_stan_maximin_latitude.txt`, lines 4 and 6.
  - Rideshare can require long waits, early shipment, and acceptance of a less suitable orbit. `01_stan_maximin_latitude.txt`, line 12.
  - Rocket and satellite performance matters; reliability and launch cadence are important, but availability has not proven dependable enough for rapid deployment. `01_stan_maximin_latitude.txt`, lines 11-12.

## 3. Key Software Design Scenarios

### Scenario 1: Compare a constellation's launch options

- **Actor:** Constellation Program and Procurement Lead.
- **Context:** The operator has 10-20 satellites of about 200 kg and needs deployment to specific orbital planes for Earth-observation or remote-sensing use. `01_stan_maximin_latitude.txt`, line 24.
- **Trigger:** The launch deadline or desired orbital coverage cannot be met by the existing rideshare or launch schedule.
- **Main Flow:**
  1. The actor enters the satellite count, approximate satellite mass, required orbit or orbital-plane need, and desired deployment period.
  2. The system shows options that match the 50-200 kg class and identifies whether the payload mass fits the stated vehicle capacity.
  3. The actor compares dedicated versus rideshare options using direct price and the named schedule-related cost factors: waiting, early shipment, integration, and wrong-orbit impact.
  4. The system presents the earliest feasible deployment information and the known vehicle qualification or launch status.
- **Alternative Flow:** If no option meets the requested orbit or timing, the actor narrows the requirement to the closest available orbital plan or returns a no-match result with the unmet constraint identified.
- **Outcome:** The actor selects or excludes an option based on vehicle fit, orbit, deployment timing, and total-cost factors rather than direct price alone.

### Scenario 2: Prepare evidence for an aerospace investment or market decision

- **Actor:** An aerospace startup commercial lead or venture due-diligence reviewer.
- **Context:** A startup has moved beyond bench-top or research-only work and needs to explain the market, schedule, costs, risks, and path to revenue and profit. `02_michael_dangelo_phantom_space.txt`, lines 177-183.
- **Trigger:** The team must decide whether to request additional investment or present a funding case.
- **Main Flow:**
  1. The startup records the addressed market, existing competitors, customer need, and market timing.
  2. It records the remaining work needed to reach a market-ready product, including schedule and resource estimates.
  3. It identifies key schedule and budget risks and states the expected route to revenue and profit.
  4. The reviewer checks whether the market exists or is credibly likely to exist, whether a clear differentiation exists, and whether the risk analysis is complete enough to support a decision.
- **Alternative Flow:** If customer evidence, competitor analysis, or resource estimates are incomplete, the system marks the relevant funding evidence as incomplete and identifies the missing decision input.
- **Outcome:** The startup has a traceable market-and-readiness case; the reviewer can accept, reject, or request clarification based on explicit evidence instead of an unsupported forecast.

## 4. Agile User Stories and Acceptance Criteria

### US-1: Enter constellation payload requirements

**Priority:** Must

**Story:** As a constellation program lead, I want to enter satellite count, approximate mass, target orbit or orbital plane, and desired deployment period so that I can determine whether a launch option fits my constellation.

**Acceptance Criteria:**
- Given a satellite mass of 50-200 kg, when the payload requirements are saved, then the system accepts and records the mass, count, orbit or orbital-plane need, and deployment period.
- Given a mass outside the supported 50-200 kg class, when the requirement is submitted, then the system labels the payload as outside the recorded market range and does not invent a vehicle match.
- The saved requirement includes values or an explicit “not provided” state for all four fields.

### US-2: Compare launch options by fit and orbit

**Priority:** Must

**Story:** As a constellation program lead, I want to compare options by satellite fit, target orbit, and availability so that I can see which launch choices meet my needs.

**Acceptance Criteria:**
- Given two options with known payload capacity and orbit coverage, when comparing them, then each result shows payload fit, orbit or orbital-plane coverage, and whether the need is met or unmet.
- The comparison does not claim orbit coverage, payload capacity, or availability that is not in the supplied vehicle data.
- An unmet orbit or capacity requirement is displayed as the reason for exclusion.

### US-3: Record direct and total-cost factors

**Priority:** Must

**Story:** As a constellation program lead, I want to view direct launch price alongside waiting, shipment, integration, and wrong-orbit cost factors so that I can compare the total commercial cost of reaching orbit.

**Acceptance Criteria:**
- If a direct launch price is provided, it is displayed separately from each named cost factor.
- The user can enter or leave blank each of waiting, shipment, integration, and wrong-orbit cost.
- A total-cost view is shown only when at least one direct or additional cost value is present; missing values are identified rather than estimated.

### US-4: Identify dedicated and rideshare deployment trade-offs

**Priority:** Should

**Story:** As a constellation program lead, I want to distinguish dedicated-flight benefits from rideshare constraints so that I can assess deployment timing and orbital-control trade-offs.

**Acceptance Criteria:**
- A launch option labeled as dedicated or rideshare shows the supplied launch type.
- If rideshare information is provided, the system records availability for long waits, early shipment, integration timing, and major plan-change limitations as separate fields.
- No assumption of dedicated or rideshare status is made where the source data is missing.

### US-5: Review current launch qualification status

**Priority:** Should

**Story:** As a prospective customer, I want to see a vehicle's public design, test, and launch status so that I can distinguish current capability from a planned first launch.

**Acceptance Criteria:**
- The vehicle record can show distinct states for design complete, component testing, stage testing, and first orbital launch target.
- A planned launch date is displayed with a label indicating that it is planned and subject to test results.
- The system does not present a planned or test status as an achieved orbital launch.

### US-6: Provide a vehicle-specification request record

**Priority:** Should

**Story:** As a prospective customer, I want to submit and track a request for the detailed vehicle specification so that I can review capacity and launch data before a procurement decision.

**Acceptance Criteria:**
- A request records the requested vehicle and the requester-provided contact or organization information.
- The request status is one of: submitted, supplied, or declined.
- The system stores but does not publish non-public specification data unless an authorization state is supplied.

### US-7: Capture aerospace market and differentiation evidence

**Priority:** Must

**Story:** As an aerospace startup commercial lead, I want to document the market need, existing competitors, market timing, and differentiation so that investors can assess whether the venture has a credible commercial case.

**Acceptance Criteria:**
- The evidence record has fields for target market, market timing, competitor count or name, unmet need, and differentiation.
- A record is incomplete until all five fields have a value or an explicit “unknown” value.
- The system does not convert an unknown market fact into a positive or negative finding.

### US-8: Produce a development-to-revenue readiness checklist

**Priority:** Must

**Story:** As an aerospace startup commercial lead, I want to compare remaining research or development work with schedule, resource, risk, revenue, and profit evidence so that I can expose gaps before seeking investment.

**Acceptance Criteria:**
- The checklist distinguishes research remaining, development remaining, market-ready work, schedule estimate, resource estimate, risk, revenue, and profit.
- A readiness gap is displayed where a required field is missing or explicitly unknown.
- The final readiness view includes only evidence entered by the user; it creates no invented market, schedule, or funding forecast.
