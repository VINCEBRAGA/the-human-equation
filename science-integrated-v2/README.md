# Integrated model, version 2

Applies three fixes to `science-integrated/run.py` without changing the original. All people are fictional. These are model outputs, not findings about real lives. Independent review: pending.

Run from the repository root: `python science-integrated-v2/run.py` (about 4 minutes; needs numpy and pandas).

## Fixes
1. **Social time counted once.** Contribution now uses baseline care hours / 6. Meaning uses baseline purpose. Both are held constant, because nothing in the repository shows how AI changes them.
2. **Retirement applied once.** Cuts apply only to people who reach 67 during the ten years. The US run already did this.
3. **Survey benchmark.** We target a potential work saving of 5.4% before outages. The benchmark comes from self-reported savings among users in a US survey week in November 2024 (Bick, Blandin and Deming, https://www.stlouisfed.org/on-the-economy/2025/feb/impact-generative-ai-work-productivity). The original implied 11.5% (US run: 13.9%).

### Potential and realized time
In the archived `run.py` and `results.csv`, `net_work_saving_pct` subtracts setup and verification **before outages**. We pool person-months with positive work hours and an AI work choice across the three fixed AI policies. Each qualifying policy-person-month gets equal weight. Adaptive is excluded from the calibration. A survey of users and this simulated measure have different denominators.

Run `python science-integrated-v2/time_savings.py` to rebuild [both measures](time_savings.csv). The realized numerator counts zero release during outages with the same denominator. The original scores already reflect outages. Across seeds 2034–2036 the original 1,000 give 5.401% potential and 5.184% realized. Recalibrating on seed 2034 to target realized savings raises the scale from 0.5209 to 0.5380. In that sensitivity run the Adaptive gap moves from −0.0684 to −0.0609 points. The archived v2 results remain the reference. The US comparison uses seed 2034 only.

## Mean Adaptive gain over Human-led, points out of 100
| Version | Original 1,000 | US 10,000 |
|---|---|---|
| Original | +0.96 | +1.59 |
| Fix 1 only | +0.39 | +0.97 |
| Fix 2 only | +1.01 | already applied |
| Fix 3 only | +0.16 | +0.53 |
| All fixes | -0.07 | +0.29 |
| All fixes, 10% work saving | +0.25 | +0.67 |

Across 20 new random seeds on the original 1,000, version 2 ranges from -0.074 to -0.065. That covers random draws only, not uncertainty in the assumptions.

## Limits
- Contribution and meaning cannot respond to AI in version 2. This is a neutral placeholder, not a finding.
- The survey covers self-reported savings at work. Savings in learning, social and care time, and the ratio between modes, are still assumed.
- Human-led is always available, yet Adaptive falls behind it for about half of the original 1,000. Its decision rule does not maximize the score it is judged on.
- Fees, skill loss, the freedom bonus and priority weights are unchanged and uncalibrated.
- The US run uses one random seed.

## Files
`results.csv` every version and sensitivity test; `dimensions.csv` gain by life dimension; `seeds.csv` 20-seed check.
