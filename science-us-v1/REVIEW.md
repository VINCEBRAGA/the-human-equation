# Review of the US population v1.1

Reviewer: Claude (Anthropic), the same AI that built the data. **This is a self-review, not the independent review the release gates require.**

## Verdict
| Question | Answer |
|---|---|
| Is the database sound? | Yes |
| Does it represent US adults? | Broadly, for the calibrated fields and the totals tested. Not for race, disability, state, wealth or debt |
| Do the models produce patterns relevant to The Human Equation? | Yes, as conditional scenarios. All four framework hypotheses hold in 20 populations |
| Does it support claims about real people's lives? | No |

## Framework hypotheses (20 populations of 1,000)
| Hypothesis | Result |
|---|---|
| H1: same outcomes, different priorities, different value | Holds: 3.4 points standard deviation |
| H2: the weakest dimension need not be the best one to improve | Holds for 85% of people |
| H3: the best strategy differs between people | Holds: Adaptive 60%, Human-led 19%, AI-First 11%, AI-Native 7%, AI-Enabled 3% |
| H4: average gain and share of people gaining can differ | Holds: AI-Native gains 0.5 points on average, yet a third of people do not gain |

H1 and H2 follow largely from the arithmetic. H3 and H4 depend on the model's assumptions.

## What drives the AI gain
Each input was shuffled between people. Time use matters most, then priority weights, digital skill, spending, AI access and savings. Privacy, support, autonomy, health, income and purpose hardly matter.

## Model limits to fix next
1. **Income has no direct effect on the AI gain.** Fees are a share of income, so rich and poor pay the same proportion. Real subscriptions usually have flat prices.
2. **Priority weights are the second-largest driver and have no US evidence.** A survey asking people to rank the seven dimensions would help most.
3. **AI barely touches wellbeing and freedom.** The model mostly moves freed time into learning, social time and rest, so growth rises by construction.
4. **AI time savings are assumptions.** Halving them cuts the Adaptive gain from 1.6 to 0.6 points.
5. **Six mechanisms are described in the framework; mainly automation is modelled.**

## Engineering checks passed
No missing or duplicate records; no broken links; days sum to 24 hours; weights sum to 1; no household split across regions; the stored value equals the recomputed equation; every field is documented; the same seed rebuilds the same people.
