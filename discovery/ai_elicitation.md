# AI Elicitation

## Scope and evidence treatment

The findings below are grounded only in the three interview transcripts under `discovery/transcripts/`.

- No claims are based on `discovery/manual_notes.md`, outside sources, or unstated assumptions.
- Guillermo Söhnlein's transcript now contains the full interview and is used alongside Stanislas Maximin and Michael D'Angelo.

## 1. Top 3 recurring commercial pain points or underserved market gaps

### 1. Launch access, targeted orbit access, and predictable deployment timing are constrained

**Finding:** Satellite operators face too few practical launch options that combine the required satellite fit, target orbit, and deployment timing. Rideshare can increase waiting, early-shipment, integration, wrong-orbit, and revenue-delay costs.

- Stanislas Maximin: “launch is very much constrained” on small satellites. `01_stan_maximin_latitude.txt`, line 4.
- Stanislas Maximin: “I can literally deploy your constellation in 10 weeks” is presented as an advantage, while rideshare and launch constraints increase waiting and delay constellation deployment. `01_stan_maximin_latitude.txt`, line 12.
- Stanislas Maximin: A Planet Labs-style customer “buy[s] every launch vehicle possible” and wants a flight “as soon as possible”; an unnamed 200 kg constellation customer also needs to reach a specific place for each satellite. `01_stan_maximin_latitude.txt`, line 24.
- Stanislas Maximin: Launch constraints caused earlier satellites to optimize for the limited orbit available rather than the desired coverage. `01_stan_maximin_latitude.txt`, line 22.
- Stanislas Maximin: “the total cost of orbit … is what matters” because a constellation is an asset that should begin generating revenue quickly. `01_stan_maximin_latitude.txt`, line 12.

**Interpretation:** There is a market gap for launch information and options that expose satellite fit, orbit, schedule, and total commercial impact rather than headline price alone.

### 2. Uncovered opportunities are difficult to discover and validate

**Finding:** Venture studios and investors need a structured way to find gaps where no qualified team is addressing an opportunity, or where an existing approach is inadequate.

- Guillermo Söhnlein: Humans to Venus is a “space focused Venture studio” with an investment thesis. `03_guillermo_sohnlein_sbp101.txt`, line 11.
- Guillermo Söhnlein: The venture-studio search is to “look for opportunities that fit our investment thesis where there is a gap where we know there's nobody doing this or there's nobody doing it right or doesn't have the right team or doesn't have the right approach right technology.” `03_guillermo_sohnlein_sbp101.txt`, line 99.
- Guillermo Söhnlein: “the commercial space sector is still so early on that there are just many instances where no team is covering a certain opportunity even if the opportunity is very big.” `03_guillermo_sohnlein_sbp101.txt`, line 102.
- Michael D'Angelo: A credible investment requires understanding the market and “the true unmet market need,” a real market, low competition, and clear differentiation. `02_michael_dangelo_phantom_space.txt`, lines 151 and 181.
- Guillermo Söhnlein: A venture fund has to wait for the right external idea, team, technology, timing, and investment size; by contrast, a venture studio can act when it identifies a gap. `03_guillermo_sohnlein_sbp101.txt`, lines 94-99.

**Interpretation:** A decision-support tool must separate broad sector opportunity from the narrower question of whether a team, technology, approach, or active market participant is already addressing it.

### 3. Long-term space visions lack accessible near-term commercial roadmaps

**Finding:** Audacious space visions attract interest but remain difficult to fund or operate unless teams define a realistic technology roadmap and a near-term business model that can generate revenue.

- Guillermo Söhnlein: Grand visions are credible “as long as they have a realistic a reasonable near-term business model and a reasonable path for how to get from today to that long-term Vision.” `03_guillermo_sohnlein_sbp101.txt`, line 42.
- Guillermo Söhnlein: Entrepreneurs need to “create the technology roadmap that it takes to get from today to that end goal” and find something on that roadmap “that today can make money or be a viable business.” `03_guillermo_sohnlein_sbp101.txt`, line 54.
- Guillermo Söhnlein: A one-company plan is difficult because “there are a lot of different issues different opportunities within the technology stack”; a series or portfolio of ventures may address them in parallel. `03_guillermo_sohnlein_sbp101.txt`, lines 91-94.
- Michael D'Angelo: A credible “gap analysis” must characterize risks and the time and resources needed to reach a market-ready product and ultimately revenue and profit. `02_michael_dangelo_phantom_space.txt`, line 177.
- Guillermo Söhnlein: Experienced CEOs from other industries want to enter space but “space to them is like this … black box they don't understand.” `03_guillermo_sohnlein_sbp101.txt`, line 109.

**Interpretation:** The stakeholder need is not only a vision or technology description; it is a vetted, staged path that identifies near-term customer value, required capabilities, risks, and an accountable team.

## 2. Target Software Design Persona

### Persona: Venture-Studio Opportunity Analyst

- **Role:** A venture-studio or investment analyst evaluating commercial space opportunities and preparing a vetted gap for an experienced co-founder CEO. `03_guillermo_sohnlein_sbp101.txt`, lines 99-100 and 109.
- **Background:** Works in a multidisciplinary team that performs customer discovery, market research, business planning, and financial analysis before launching a venture. `03_guillermo_sohnlein_sbp101.txt`, line 90.
- **Goals:**
  - Identify an opportunity that fits the investment thesis and has no suitable team or approach serving it. `03_guillermo_sohnlein_sbp101.txt`, lines 99-102.
  - Translate a long-term technology or mission vision into a practical roadmap with revenue-generating steps. `03_guillermo_sohnlein_sbp101.txt`, lines 54 and 91-94.
  - Compare market demand, operator concentration, orbit access, and regional gaps before recommending follow-up research.
  - Present a concise, traceable evidence set to experienced CEOs and investors who may not already understand space. `03_guillermo_sohnlein_sbp101.txt`, line 109.
- **Frustrations/Hassles:**
  - The space sector is specialized and difficult for experienced CEOs from other industries to understand. `03_guillermo_sohnlein_sbp101.txt`, line 109.
  - Venture opportunities can be missed while waiting for an external founder, team, technology, timing, or deal size to align. `03_guillermo_sohnlein_sbp101.txt`, lines 94-99.
  - A grand vision can be difficult to manage as a day-to-day business unless it has a near-term business model and path to revenue. `03_guillermo_sohnlein_sbp101.txt`, lines 42 and 45.
  - Launch access can constrain the deployment of small satellites and constellations. `01_stan_maximin_latitude.txt`, lines 4 and 24.

## 3. Key Software Design Scenarios

### Scenario 1: Discover and qualify an uncovered market gap

- **Actor:** Venture-Studio Opportunity Analyst.
- **Context:** The studio has an investment thesis and is comparing near-term commercial opportunities across launch and satellite markets. `03_guillermo_sohnlein_sbp101.txt`, lines 99-102.
- **Trigger:** The analyst needs to determine whether a plausible opportunity is already covered by a suitable team or approach.
- **Main Flow:**
  1. The analyst enters or selects a market segment, orbit, purpose, region, operator concentration, and desired mass range.
  2. The system shows existing satellite demand, operator concentration, launch-provider concentration, and regional patterns.
  3. The analyst records whether the segment is commercial, government, or military, the current operators or providers, and known gaps.
  4. The system marks missing or unknown evidence rather than converting it into a positive or negative finding.
- **Alternative Flow:** If the evidence is incomplete, the analyst creates a follow-up research item and does not classify the segment as uncovered.
- **Outcome:** The analyst has a traceable gap candidate that identifies the market thesis, coverage, concentration, and evidence limitations.

### Scenario 2: Build a staged near-term roadmap from a long-term vision

- **Actor:** Venture-Studio Opportunity Analyst and experienced co-founder CEO.
- **Context:** The team is evaluating a long-term space vision and must identify a near-term business model that can make money or become viable. `03_guillermo_sohnlein_sbp101.txt`, lines 54 and 91-94.
- **Trigger:** The team must decide whether to create or launch a venture along one stage of the technology roadmap.
- **Main Flow:**
  1. The team records the long-term goal and the high-level technology roadmap.
  2. The analyst identifies a near-term customer need, capability, and proposed revenue-generating step.
  3. The team records remaining work, risks, required resources, schedule, differentiation, and a path to revenue and profit.
  4. The co-founder CEO or reviewer confirms whether the evidence supports proceeding, revising, or stopping.
- **Alternative Flow:** If the near-term value proposition or resource evidence is missing, the system marks the stage as incomplete and identifies the missing decision input.
- **Outcome:** The team has a staged, evidence-labelled roadmap instead of an unsupported audacious-vision narrative.

## 4. Agile User Stories and Acceptance Criteria

### US-1: Enter constellation payload requirements

**Priority:** Must

**Story:** As a constellation program lead, I want to enter satellite count, approximate mass, target orbit or orbital plane, and desired deployment period so that I can determine whether a launch option fits my constellation.

**Acceptance Criteria:**
- Given a satellite mass of 50-200 kg, when the payload requirements are saved, then the system accepts and records the mass, count, orbit or orbital-plane need, and deployment period.
- Given a mass outside the 50-200 kg market range described in the interviews, when the requirement is submitted, then the system labels the payload outside that recorded range and does not invent a vehicle match.
- The saved requirement includes values or an explicit “not provided” state for all fields.

### US-2: Compare launch options by fit and orbit

**Priority:** Must

**Story:** As a constellation program lead, I want to compare options by satellite fit, target orbit, and availability so that I can see which launch choices meet my needs.

**Acceptance Criteria:**
- Given two options with known payload capacity and orbit coverage, when comparing them, then each result shows payload fit, orbit or orbital-plane coverage, and whether the need is met or unmet.
- The comparison does not claim orbit coverage, payload capacity, or availability that is not in the supplied vehicle data.
- An unmet orbit or capacity requirement is displayed as the reason for exclusion.

### US-3: Record direct and total-cost factors

**Priority:** Must

**Story:** As a constellation program lead, I want to view direct launch price alongside waiting, shipment, integration, wrong-orbit, and revenue-delay factors so that I can compare the commercial cost of reaching orbit.

**Acceptance Criteria:**
- If a direct launch price is provided, it is displayed separately from each named schedule or orbit-related factor.
- The user can enter or leave blank waiting, shipment, integration, wrong-orbit, and revenue-delay values.
- A total-cost view is shown only when supplied values exist; missing values are identified rather than estimated.

### US-4: Identify dedicated and rideshare deployment trade-offs

**Priority:** Should

**Story:** As a constellation program lead, I want to distinguish dedicated-flight benefits from rideshare constraints so that I can assess deployment timing and orbital-control trade-offs.

**Acceptance Criteria:**
- A launch option labeled as dedicated or rideshare shows the supplied launch type.
- Rideshare information can record long waits, early shipment, integration timing, and limitations on major orbital-plan changes.
- No dedicated or rideshare status is inferred where the source data is missing.

### US-5: Review current launch qualification status

**Priority:** Should

**Story:** As a prospective customer, I want to see a vehicle's public design, test, and launch status so that I can distinguish current capability from a planned first launch.

**Acceptance Criteria:**
- The vehicle record can show distinct states for design, component testing, stage testing, and first orbital launch target.
- A planned launch date is displayed as planned and subject to test results.
- The system does not present a planned or test status as an achieved orbital launch.

### US-6: Search and qualify uncovered space-market gaps

**Priority:** Must

**Story:** As a venture-studio opportunity analyst, I want to search a market segment and record existing teams or approaches so that I can determine whether the segment is uncovered or inadequately served.

**Acceptance Criteria:**
- The search record includes market segment, investment-thesis fit, orbit or purpose, team coverage, approach coverage, and evidence status.
- A segment is not marked “uncovered” unless the relevant team and approach fields have been reviewed.
- If coverage evidence is missing or unknown, the system labels it “requires verification” rather than making an uncovered claim.

### US-7: Capture aerospace market, differentiation, and investment evidence

**Priority:** Must

**Story:** As an aerospace startup commercial lead or investor, I want to document market need, competitors, market timing, differentiation, risks, and the path to revenue so that the venture can be assessed credibly.

**Acceptance Criteria:**
- The evidence record has fields for target market, market timing, competitor or team coverage, unmet need, differentiation, schedule, resources, risks, revenue, and profit.
- A record is incomplete until each required field has a value or an explicit “unknown” state.
- The system does not convert an unknown market fact into a positive or negative finding.
- Michael D'Angelo's investor need for a credible gap analysis and existing or highly probable market is represented as a review criterion, not an invented threshold.

### US-8: Produce a staged technology-to-revenue roadmap

**Priority:** Must

**Story:** As a venture-studio opportunity analyst, I want to break a long-term vision into technology, business, resource, schedule, and near-term revenue stages so that it can be tested for viability.

**Acceptance Criteria:**
- The roadmap has a long-term goal, intermediate capability stages, near-term customer or commercial step, remaining work, resource estimate, risks, and revenue model.
- A stage is incomplete when a required near-term business or resource field is missing or unknown.
- The roadmap explicitly distinguishes a long-term vision from a near-term viable business step.
- The system can mark an opportunity for review by an experienced co-founder CEO or investment reviewer.
