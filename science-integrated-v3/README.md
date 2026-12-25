# Best plan: a decision rule aligned with U

The Adaptive rule picks modes with a monthly proxy score that differs from U, the value it is judged on. **Best plan** aims at U directly. Adaptive keeps its name and behavior, so published results keep their meaning. All people are fictional, and these are model outputs, not findings about real lives. Independent review: pending.

Run from the repository root (needs `science-integrated-v2/`, numpy and pandas on Linux or macOS):

    python science-integrated-v3/run.py original   # about 10 minutes
    python science-integrated-v3/run.py us         # about 12 minutes

## The rule
Each person picks one plan at the start: a preferred mode for work, learning, social and care. We simulate all 256 combinations. Among plans within 0.01 points of the highest mean year-10 score, we minimize the sum of preferred mode codes (Human-led 0, AI-Enabled 1, AI-First 2, AI-Native 3). Remaining ties go to the first plan in lexicographic order. The code sum differs from the number of activities with AI and from actual use. Monthly access, privacy and cash limits still apply.

Planning and evaluation use separate seeds. Planning reassigns income shocks within employment groups where available. An individual can still draw their own shock history.

`gain_expected_when_planning` is the mean gain from the selected plans. `max_candidate_gain` is the mean of each person’s highest candidate gain before applying the tie rule. Both use the planning simulations against the all-Human-led plan. With v2 + privacy on the original population these are +0.147555 and +0.151533 points, respectively. The separate test gain is +0.144008 points.

## The privacy term
U had no cost for privacy below the hard limit. The "+ privacy" versions subtract 0.04 x total modeled privacy cost from the freedom outcome, so U still has seven dimensions and weights that sum to one. The coefficient equals the freedom credit per released hour by design. Adaptive’s proxy instead weights privacy by the Freedom weight and time by the sum of the Wellbeing, Connection and Growth weights. The implied trade-off varies by person. It is an assumption with no external evidence, so 2x and 4x are also tested.

## Mean gain over Human-led, points out of 100
| Model | Adaptive | Best plan | Behind Human-led, Adaptive | Behind, Best plan |
|---|---|---|---|---|
| Original model, 1,000 people | +0.96 | +1.65 | 28.2% | 2.4% |
| v2, 1,000 people | -0.07 | +0.17 | 48.5% | 1.6% |
| **v2 + privacy, 1,000 people** | **-0.14** | **+0.14** | **54.8%** | **1.8%** |
| v2 + privacy x2 | -0.22 | +0.12 | 59.0% | 2.3% |
| v2 + privacy x4 | -0.37 | +0.09 | 63.9% | 3.7% |
| v2 with 10% work saving, no privacy term | +0.25 | +0.57 | 35.1% | 1.8% |
| v2, US 10,000 | +0.29 | +0.38 | 18.4% | 3.5% |
| **v2 + privacy, US 10,000** | **+0.27** | **+0.37** | **19.5%** | **3.7%** |

"Behind" means more than 0.01 points below Human-led.

## How to read this
- **Planning includes Human-led.** Its code sum is zero, so the selected planning score cannot fall below Human-led. Scores on separate test runs can fall below it. These are simulated comparisons.
- **The rule assumes the model is known and correct.** Real people do not have that. It is an approximate upper benchmark for fixed plans, not advice.
- Plans are fixed for ten years. A rule that revises them could do better.
- Every person's plans are tested while the rest of the network uses the same plan, a small approximation.
- The US run uses 2 planning seeds and the 1,000-person runs use 4. All v2 placeholders and uncalibrated assumptions carry over.

## Files
`results-*.csv` every policy, with the range over other random seeds; `plans-*.csv` share of people choosing each mode by activity.
