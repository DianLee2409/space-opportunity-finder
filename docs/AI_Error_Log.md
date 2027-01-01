# AI-Harnessed Development Error & Intervention Log

> Purpose: Track concrete moments where GitHub Copilot (Agent / Chat) made technical, analytical, or scoping errors across the SDLC, how human verification caught them, and what corrective action was taken. This log serves as primary evidence for the Critical Reflection section of the coursework report.

---

## Incident #01 — Silent File Truncation Misdiagnosed as "Insufficient Evidence"
* **Date:** 31 December 2026
* **SDLC Phase:** Phase 1 — Requirements & Discovery (Inductive Elicitation)
* **AI Tool / Mode:** GitHub Copilot (VS Code Agent Mode)
* **Artefacts Affected:** `discovery/transcripts/03_guillermo_sohnlein_sbp101.txt`, `discovery/ai_elicitation.md`, `discovery/user_stories.md`

### What Went Wrong
When asked to analyse all three interview transcripts using the grounded rules in `discovery/agent_instructions.md`, Copilot reported:
> *"Insufficient evidence in transcripts for Guillermo Sohnlein / SBP101: the transcript contains only a launch countdown and a brief episode title, not an interview with actionable stakeholder evidence."*

In reality, the file contained the complete ~6,000-word interview transcript. However, because the raw auto-generated transcript had no line breaks (the entire interview body sat on a single unbroken line immediately after the countdown), the Copilot agent's file-reading tool silently truncated the line after the first few hundred characters. Instead of flagging a file-read or line-length limitation, the LLM interpreted the truncated snippet as an empty transcript and confidently excluded Guillermo Söhnlein from all pain points, personas, scenarios, and user stories.

### How It Was Caught (Human Verification)
Caught immediately through **Triangulation** (Lecture 3): comparing `discovery/ai_elicitation.md` against my independent human baseline in `discovery/manual_notes.md`, where I had manually coded Guillermo Söhnlein's themes (the space "black box" for non-space CEOs, venture-studio gap discovery, and near-term commercial stepping stones).

### Root Cause (Link to Course Theory)
* **Agentic Harness / Tooling Limitation (Lecture 1 & Lecture 10):** Illustrates that a confident, rule-compliant final answer from an LLM can mask an upstream pipeline/tool failure if intermediate tool behaviour is not inspected (Observability gap).
* **Input Formatting Sensitivity:** Unstructured single-line plain text breaks line-oriented file inspection tools used by coding agents.

### Corrective Action & Lesson Learned
1. Ran a short Python line-wrapping script to break `03_guillermo_sohnlein_sbp101.txt` into ~80-word lines without altering a single word of the original transcript.
2. Re-ran the grounded agent on the reformatted transcript in a fresh chat session (`/new`) and re-triangulated `discovery/user_stories.md`.
3. **Rule for Future Phases:** Always inspect raw text/data formatting (line length, encodings, column headers) before delegating analysis to an agent, and never treat a confident "no evidence" response as proof without verifying what the agent actually read.

---

## Incident #02 — Over-Conservative Scoping Stripped Core Business Value (Descriptive vs. Actionable)
* **Date:** 31 December 2026
* **SDLC Phase:** Phase 1 — Requirements Consolidation (Deductive Framing)
* **AI Tool / Mode:** GitHub Copilot (VS Code Agent Mode)
* **Artefacts Affected:** `discovery/user_stories.md`

### What Went Wrong
After pivoting to the static **UCS Satellite Database** (7,560 active satellites as of 1 May 2023), Copilot correctly noted that UCS lacks direct launch-cost figures and that interviewees did not supply numeric gap thresholds. However, because `agent_instructions.md` strictly forbade inventing facts, Copilot over-corrected and explicitly prohibited any recommendation logic in `discovery/user_stories.md` (*"Do not implement a predictive score... A market-gap or concentration result is descriptive, not a... recommendation"*).

### How It Was Caught (Human Verification)
Caught by cross-checking Copilot's draft requirements against the coursework brief (*"an application... which ultimately makes recommendations for entering the Space industry in terms of market opportunities"*) and Lecture 8's data-visualisation principle (moving beyond mere *description* to *diagnosis* and *action*).

### Root Cause (Link to Course Theory)
* **Goal Misalignment / Rigid Guardrail Transfer:** The agent carried over strict inductive guardrails (designed for transcript reading) into the deductive software-design phase, sacrificing the core business objective rather than designing a transparent compromise.

### Corrective Action & Lesson Learned
1. Directed Copilot to add **R1.5 (Transparent Rule-Based Market Opportunity & Entry Recommendation Engine)** — keeping full honesty about UCS limitations (no launch cost, static snapshot as of 1 May 2023, no black-box financial forecast) while ranking underserved commercial niches via explicit, user-visible rules (mass-class demand, Top-2/HHI launch-provider concentration, regional coverage gaps).
2. Also removed scope-creeping boilerplate Copilot had added to R3 (Docker Compose and authenticated maintenance workflows) to maintain the **KISS principle** (Lecture 6).

---

## Incident #03 — Invalid PlantUML Syntax Hallucinated Inside Mermaid Use Case Diagram & Missing Offline Plotly Asset Constraint
* **Date:** 1 January 2027
* **SDLC Phase:** Phase 2–3 — Architecture / Design Verification
* **AI Tool / Mode:** GitHub Copilot (VS Code)
* **Artefacts Affected:** `docs/architecture_and_diagrams.md`, `docs/github_issues_plan.md`

### What Went Wrong
Copilot generated a `usecaseDiagram` block inside a Mermaid code fence in the "(b) UML Use Case Diagram" section. `usecaseDiagram` and the associated PlantUML `actor` / `rectangle` / `(Use Case) as ...` syntax are not valid Mermaid syntax, so the diagram would have failed during Mermaid export or rendering despite appearing plausible in Markdown. Copilot also described Plotly views in the architecture without explicitly requiring the JavaScript asset to remain local, leaving the offline/UAT-10 constraint implicit and creating a risk of an external-CDN implementation.

### How It Was Caught (Human Verification)
Caught through manual design review before diagram export and implementation. The reviewer inspected the Mermaid fence against the requested flowchart and UML notation, and cross-checked the presentation tier and Issue #6 offline-Docker acceptance criteria for a complete offline dependency constraint.

During subsequent VS Code Markdown Preview verification, a second Mermaid defect was caught in the "(c) UML Sequence Diagram": semicolons in sequence messages and the `Note` line were parsed as Mermaid statement delimiters, causing a parse error. The sequence text was corrected to use commas or dashes instead.

### Root Cause (Link to Course Theory)
* **Syntax Hallucination Across Modelling DSLs (Lecture 8 — Data Visualisation / Architecture and Modelling):** LLM-generated diagrams can blend familiar syntax and identifiers from incompatible domain-specific languages (here, PlantUML with Mermaid), because both describe UML-style concepts even though their grammars differ. The defect demonstrates why diagrams require parser or renderer validation and human DSL review before implementation.
* **Offline Architectural Constraints Checked Upfront (Lecture 6 — KISS / Architecture Quality Attributes):** Architecture reviews must make non-functional quality attributes explicit. "Runtime pages make no outbound requests" was too broad until it also specified that Plotly JavaScript must be bundled or self-hosted, so UAT-10 was not enforceable from the draft alone.

### Corrective Action & Lesson Learned
1. Replaced the invalid PlantUML block with valid Mermaid `flowchart LR` syntax, using an Actor node and oval `([UC1 ...])` use-case nodes inside a `subgraph "Space Opportunity Finder"` system boundary.
2. Added an explicit Presentation-tier and cross-cutting constraint that Plotly JavaScript must be bundled/served locally with no external CDN, using `app/static/js/plotly.min.js` or `include_plotlyjs=True`.
3. Added the matching zero-CDN/no-external-network acceptance criterion to Issue #7, consistent with Issue #6.
4. **Rule for Future Phases:** Validate diagram DSL syntax by rendering before export, and explicitly trace every offline/network quality requirement to implementation acceptance criteria; do not assume that an adjacent constraint covers asset-loading dependencies.

---

## Incident #04 — Unit Tests Passed While Masking a >100% Commercial Coverage Calculation Bug in R1.5
* **Date:** 1 January 2027
* **SDLC Phase:** Phase 3 — Implementation / Logic Verification
* **AI Tool / Mode:** GitHub Copilot (VS Code)
* **Artefacts Affected:** `app/services.py`, `tests/test_data_and_logic.py`

### What Went Wrong
`coverage_proxy()` counted known operator countries and launch sites across **all** candidate records, but divided those counts by the commercial-only volume. Government and other non-commercial records could therefore push the calculated coverage above 100%, while also inflating `distinct_known` with values that do not describe commercial operators. The data dictionary defines this regional coverage proxy using commercial candidate records only.

### How It Was Caught (Human Verification)
Reviewing the R1.5 denominator against the implementation exposed the mismatch. The existing test fixtures used 100% commercial mock records, so all-user known counts happened to equal the commercial-only counts and the tests passed without exercising the failing mixed-population case.

### Root Cause (Link to Course Theory)
* **Lab 3 — “All tests pass ≠ valid business logic”:** Passing tests establish behavior only for their input cases. A suite made exclusively of 100% commercial fixtures could not reveal a denominator/numerator population mismatch hidden by non-commercial records in real candidate data.

### Corrective Action & Lesson Learned
1. Changed `coverage_proxy()` to filter commercial records before computing known-value summaries, ensuring coverage uses the commercial population consistently and excluding non-commercial countries/sites from `distinct_known`.
2. Added a mixed Commercial + Government regression test (10 commercial and 30 government records) that checks coverage stays at or below 100% and only commercial countries/sites are counted.
3. **Rule for Future Phases:** Construct test fixtures that challenge population and denominator boundaries, not only happy-path records; trace each reported metric's numerator and denominator to the data dictionary.