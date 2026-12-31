# Manual Discovery Notes (Human Baseline for Triangulation)
- **Date:** 31 December 2026
- **Method:** Inductive manual coding conducted prior to AI agent interrogation (following Lecture 3 ethnographic principles & Lecture 5 inductive requirements elicitation)
- **Target Domain & Data Context:** Commercial Small-Satellite Launch & Space Market Entry (Static Dataset: UCS Satellite Database — 7,560 active satellites as of 1 May 2023)
- **Data Quality Note:** Initially considered FAA Commercial Space Data + Kaggle Launches, but pivoted to the single static UCS Satellite Database to meet the ≥2,000-record requirement cleanly, avoid cross-dataset entity-matching noise (KISS principle), and directly quantify the 50–200 kg LEO commercial satellite segment highlighted in the interviews.
- **ASR Transcript Note:** Auto-generated transcripts contain domain speech-recognition errors (e.g., "IR in group" = ArianeGroup, "Zia" = Zephyr, "right chair" = rideshare, "evolution atmosphere" = Venusian atmosphere).

---

## 1. Stanislas Maximin (Founder & Executive Chairman, Latitude — France)
*Source: Space Business Podcast #138 ("European Micro-Launch")*

* **Business Context & Market Signal:**
  * Latitude positions itself as a space logistics and infrastructure provider ("building the rails") targeting 50–200 kg small satellites into Low Earth Orbit (LEO) via its Zephyr micro-launcher.
  * Launch does not create direct value on Earth, but it is the bottleneck that unlocks all downstream space applications.
  * The small-sat dedicated launch niche (50–200 kg per orbital plane) is projected to remain strong through ~2035 before super-heavy vehicles (e.g., Starship) reshape satellite sizing.
  * Highlights severe European market fragmentation: too many nationally subsidised micro-launchers (France, UK, Germany, Spain) competing for public grants rather than true commercial competitiveness, contrasting sharply with the US's massive domestic contract market and India's low-cost engineering advantage.
* **Key Pain Points / Hassles:**
  * **Launch supply bottleneck:** Small-satellite operators struggle to get into their desired specific orbits (e.g., dawn-dusk orbits) quickly.
  * **Hidden "Total Cost to Orbit" on rideshares:** While SpaceX rideshare looks cheaper upfront ($30–40M vs. ~$75M dedicated), waiting years between rideshare slots, shipping satellites early, and accepting suboptimal orbits delays revenue by 2–3 years — inflating effective total cost by 40% to 2x.
  * **High incumbent pricing & limited cadence:** Existing small-launch leader (Rocket Lab Electron) charges ~$7.5–8.5M per flight with ~$7M COGS (still unprofitable on launch alone) and faces cadence ceilings (~25 flights/year) plus reliability pressures.
  * **Post-first-launch survival trap:** Reaching orbit once is not enough for commercial viability (e.g., Astra, Virgin Orbit burned $500M–$1B without sustainable production cadence).
* **Stakeholders / Target Users Mentioned:**
  * Small-satellite constellation operators (especially Earth observation / remote sensing companies deploying 10–20 satellites across distinct orbital planes), European/international launch startups, and institutional policymakers/investors.
* **Standout Quotes:**
  > "what my customer need is a cheap Enough Rocket compared to the other direct competitors um but also a cheap enough service that compared to other Solutions like right chair [rideshare]... they need um to also have very fast launches and a lot of launches every year so that they can deploy the constellations."
  > "the total costs like waiting between each right chair [rideshare] launches the cost of um going in the wrong orbit which reduces your performance... all that amounts to about anywhere from 40% to two times more expensive than uh dedicated fights."
  > "if you want competitiveness you need competition otherwise you're just lying to yourself."
* **My Initial Business Hunch:**
  * Constellation operators and launch startups need a quantitative tool that segments active commercial satellites by **launch mass (especially the 50–200 kg small-sat niche), orbit class (LEO/SSO), purpose, and launch-vehicle/regional concentration** to spot underserved launch markets outside SpaceX/US rideshare dominance.
---

## 2. Michael D'Angelo (Co-founder & CBO, Phantom Space; Managing Partner, Wolverine Capital — US)
*Source: SpaceBase Podcast #77 ("Pioneering from Two Hemispheres")*

* **Business Context & Market Signal:**
  * Brings 35+ years across aerospace engineering, FAA flight certification, commercial startups (Rocket Racing League, Moon Express, Ceres Robotics, Phantom Space), and deep-tech VC (Wolverine Capital, Quitnet Fund in New Zealand).
  * Illustrates the "ecosystem cascade" effect: a single anchor launch company (Rocket Lab in New Zealand) creates manufacturing talent, supply chains, and investor confidence that pulls in follow-on aerospace startups and venture capital.
  * Warns against hyped long-term narratives (e.g., "multi-trillion-dollar" asteroid mining) that ignore terrestrial market economics and oversupply.
* **Key Pain Points / Hassles:**
  * **Chronic schedule and budget overruns:** Commercial space ventures historically underestimate both time and capital required to reach operational readiness.
  * **Weak "Gap Analysis" from R&D to Revenue:** Investors reject benchtop R&D startups because founders fail to credibly quantify the risks, uncertainties, and resources needed to move from prototype to revenue and profit.
  * **FAA regulatory & safety shock risk:** Regulatory scrutiny directly impacts capital survival — during the Rocket Racing League era, a fatal accident at the Reno Air Races led the NTSB and FAA to ground related activities and revise rule sets, triggering investor hesitation and capital withdrawal.
  * **Market validation deficit:** Founders pitch investors before verifying whether a real market already exists with relatively low competition and clear differentiation.
* **Stakeholders / Target Users Mentioned:**
  * Deep-tech / aerospace venture capital investors and investment committees performing due diligence, commercial space founders seeking capital, and aviation/space regulators (FAA).
* **Standout Quotes:**
  > "All kinds of endeavors connected to commercial space have historically run long on the projected time it will take to accomplish it and, equally importantly, the budget as well."
  > "So I'll be looking for a very well defined gap analysis that shows with credibility and characterizes the risks and uncertainties in getting from today to revenue and profit because ultimately that's the holy grail."
  > "Based on a market that's either of a high probability to exist tomorrow, if it does not exist today, or better, the market already exists with a relatively low number of competitors, where the company I invest in has a clear path to differentiation."
* **My Initial Business Hunch:**
  * Space VC analysts and founders conducting due diligence need an evidence-based **Market Gap Analysis** tool grounded in real active-satellite deployment data (UCS) to identify growing commercial segments with low operator/launch-provider concentration and a credible path to differentiation.

---

## 3. Guillermo Söhnlein (Serial Space Entrepreneur & Investor; Founder & Chairman, Humans2Venus)
*Source: Space Business Podcast #101 ("Humans2Venus")*

* **Business Context & Market Signal:**
  * Building a space-focused **Venture Studio** (*Humans2Venus*) to systematically attack gaps across the space technology stack in parallel rather than building one startup at a time.
  * Compares today's commercial space sector to the **mid-to-late 1990s internet**, except far more specialized (closer to pharmaceuticals): huge commercial opportunities remain completely uncovered because no qualified team is targeting them yet.
  * Reliable, high-cadence space transportation (launch) is identified as the foundational prerequisite enabling every other long-term space market.
* **Key Pain Points / Hassles:**
  * **The "Black Box" barrier for outside talent & capital:** Experienced entrepreneurial CEOs and investors from non-space industries want to enter the space sector, but lack accessible, structured market intelligence to understand where viable commercial gaps lie.
  * **Long-term vision vs. near-term revenue gap:** Audacious space visions (e.g., asteroid mining, off-world habitats) attract talent, but companies fail day-to-day unless they identify concrete, revenue-generating stepping stones along the technology roadmap.
  * **Passive deal-flow blindness:** Traditional VC funds wait for founders to pitch and often realize too late that profitable market gaps have zero strong teams addressing them.
* **Stakeholders / Target Users Mentioned:**
  * Space venture studio builders, pre-seed/seed space VC analysts (e.g., e2mc), and experienced non-space CEOs looking to launch or lead vetted commercial space ventures.
* **Standout Quotes:**
  > "as long as they have a realistic a reasonable near-term business model and a reasonable path for how to get from today to that long-term Vision."
  > "let's look for opportunities that fit our investment pieces [thesis] where there is a gap where we know there's nobody doing this or there's nobody doing it right."
  > "there are a lot of experienced CEOs out there who've had success in other Industries and... space to them is like this... black box they don't understand."
* **My Initial Business Hunch:**
  * A decision-support web app that demystifies the commercial space "black box" for venture studios, VC analysts, and incoming non-space executives — surfacing **under-served commercial satellite purposes, launch-vehicle bottlenecks, and regional operator gaps** — directly supports systematic gap discovery before committing capital.

---

## 4. Cross-Interview Synthesis (Human Baseline)
* **Recurring Theme 1 — The Launch Bottleneck & Concentration Risk:** All three interviewees confirm that space transportation is the foundational enabler of the space economy, yet commercial launch remains constrained by high incumbent dominance, uneven geographic distribution (US dominance vs. fragmented Europe/emerging hubs like NZ), cost-to-orbit trade-offs, and cadence/reliability risks.
* **Recurring Theme 2 — Need for Evidence-Based Market Gap Analysis:** Both investors (D'Angelo and Söhnlein) emphasise that capital flows to ventures backed by a **credible gap analysis** — identifying real, near-term markets with low competition and clear differentiation rather than unverified R&D hype.
* **Recurring Theme 3 — Regulatory & Operational Friction Drives Commercial Viability:** FAA licensing/regulatory governance (D'Angelo), repeatable launch cadence beyond the first flight (Maximin), and bridging the "black box" for non-space executives (Söhnlein) determine whether a space venture reaches revenue or runs out of cash.
* **Connection to Static Data (UCS Satellite Database — 7,560 active satellites as of 1 May 2023):**
  * **`Launch Mass (kg)` & `Class/Type of Orbit` (LEO, Sun-Synchronous, GEO):** Directly tests Maximin's claim that the 50–200 kg LEO/SSO constellation segment is the core sweet spot for dedicated micro-launchers.
  * **`Users` (Commercial vs. Government/Military) & `Purpose` (Communications, Earth Observation, Tech Dev):** Quantifies real commercial demand versus institutional demand, grounding D'Angelo's requirement for an existing commercial market rather than speculative R&D.
  * **`Launch Vehicle`, `Launch Site`, `Operator/Owner` & `Country of Operator/Owner`:** Measures incumbent launch dominance (e.g., SpaceX Falcon 9 rideshares vs. Rocket Lab Electron vs. European/international launchers) and regional market concentration to expose underserved entry niches for Söhnlein's Venture Studio / VC thesis.
  * **Data Scope Limitation (Documented Upfront):** UCS paused updates on **1 May 2023** and does not include direct launch-price figures or post-2023 missions; therefore, cost trade-offs from the interviews are framed alongside quantitative proxy metrics (launch concentration, mass-class share, and commercial growth trends up to May 2023).
* **Evidence Gaps / Questions for Follow-up with Custom Copilot Agent:**
  1. None of the interviewees specify the exact quantitative thresholds that define an "attractive underserved market gap" (e.g., Herfindahl/top-3 provider concentration share or minimum satellite volume per niche).
  2. Interviews provide strategic pain points (inductive evidence) but do not specify Flask web UI workflows, filtering controls, or visualisations — requiring deductive requirements engineering (ISO/IEC/IEEE 29148) in the next phase.
  3. How can the app translate descriptive UCS satellite statistics into an actionable **Commercial Opportunity Score / Market-Entry Recommendation** for a Space VC Analyst or Launch Strategist?