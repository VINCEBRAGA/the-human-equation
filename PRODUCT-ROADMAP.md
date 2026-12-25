# Proposed 90-day roadmap

Day 1 is founder-approved kickoff; dates and staffing are not commitments.

| Window | Owners | Deliverables | Exit gate |
|---|---|---|---|
| 1–7 | A00 A08 | Freeze baseline, reconcile PR priorities, governance | Founder accepts scope |
| 8–30 | A04 A07 A09 | Reapply PR10 corrections, verify PR16, reconcile PR8/9, isolate HE11 | Reproducibility and regression evidence |
| 31–45 | A03 A05 A10 | Security, accessibility, privacy and pilot protocol | Qualified ethics and privacy review |
| 46–70 | A05 A06 A11 | Consent-based feasibility pilot and market discovery | Documented results and remediation |
| 71–90 | A12 A08 A09 | Pricing tests, support, release candidate | Founder go/no-go |

Archive PR11, reconcile PR1, compare and close superseded PR13 only with approval. Initial positioning: AI literacy and reflection, not life prediction. Pilot is not scientific validation. Pricing remains a hypothesis.

## Future development: one equation, many countries

**Goal:** a synthetic database that works across countries, not only the United States or the Philippines. Founder direction, 25 December 2026.

**Design:** the seven dimensions and the arithmetic are shared. Income, prices, hours, health and wellbeing levels belong to each country. Differences between people come on top. "Universal" is a claim to test, not a starting point.

| Step | Status |
|---|---|
| Record the test plan before collecting wellbeing data | Done: [test plan](science-global-v1/TEST-PLAN.md) |
| First version: Philippines, Indonesia, United States, Kenya, with Brazil held back | Done: [results](science-global-v1/README.md). Only health was predictable across countries, and that did not repeat below |
| Test the equation on real people with the World Values Survey, 66 countries | Done: [results](science-global-v1/wvs/README.md). Shared weights work across countries; country levels do not transfer. Non-profit use only |
| Replace published averages with Global Flourishing Study records | Next. Needs the data downloaded from the Center for Open Science |
| Add growth, time use, AI prices and AI time savings by country | Not started |
| Run the 52 models in each country | Not started. Depends on the row above |
| Retest on held-back countries with new pass marks written first | Not started |

Say "tested in 22 countries" only for what was tested. Do not say "universal" and do not rank countries.

## Future development: The Human Equation survey (2,000 people)

**Goal:** collect our own data from 2,000 consenting adults, to replace borrowed numbers and to run the main test of the equation. Founder direction, 25 December 2026. Not started. Dates, budget and owners are not set.

**Why it is needed:** priority weights now come from published trade-off surveys ([science-us-v2](science-us-v2/README.md)). Those surveys did not ask about our seven dimensions as a set, and which fictional person gets which priorities is still random.

The size matches the draft [validation plan](docs/VALIDATION-PLAN.md): 500 people to tune and 1,500 held back for the test. Proposed split: 500 people in each of the Philippines, Indonesia, the United States and Kenya, with 125 for tuning and 375 for the test in each. That allows comparison across countries but gives less certainty about any one of them.

| Stage | People | What happens | Must be true before the next stage |
|---|---|---|---|
| 1. Prepare | 0 | Final questions, consent, privacy and deletion process, ethics review, pass marks registered publicly | Qualified ethics and privacy review recorded |
| 2. Pilot | About 50, not counted in the 2,000 | Check that people understand the questions and finish them | Problems fixed, questions frozen |
| 3. Tuning sample | 500 | Set group weights and recheck the sample size | Analysis code frozen |
| 4. Test sample | 1,500 | Opened once, for the registered test | Result published, pass or fail |
| 5. Update | | Replace published weights with survey weights, link priorities to age, income and health, rerun all 52 models | Independent review |

**Proposed content:** satisfaction with each of the seven dimensions, 100 points shared across them, a short set of trade-off choices, life satisfaction, and basic background. The trade-off choices are an addition to the validation plan. They would let the results be compared with the published studies.

**Decisions for the founder**
- **Which countries.** The four above are proposed because the database now covers them. Translation and local ethics rules add cost in each one.
- **How people are recruited.** Beta visitors choose themselves and cannot stand in for the public. A paid panel with quotas costs more but supports wider claims.
- **Following up.** One survey cannot test the ten-year simulation. Asking consent to be contacted again keeps that open.

Never store participant records in this public repository.
