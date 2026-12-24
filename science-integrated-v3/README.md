# Best plan: a decision rule aligned with U

The Adaptive rule picks modes with a monthly proxy score that differs from U, the value it is judged on. **Best plan** aims at U directly. Adaptive keeps its name and behavior, so published results keep their meaning. `science-integrated/` and `science-integrated-v2/` are unchanged. All people are fictional, and these are model outputs, not findings about real lives. Independent review: pending.

Run from the repository root (needs `science-integrated-v2/`, numpy and pandas on Linux or macOS):

    python science-integrated-v3/run.py original   # about 10 minutes
    python science-integrated-v3/run.py us         # about 12 minutes

## The rule
Each person picks one plan at the start: a preferred mode for work, learning, social and care. All 256 combinations are simulated and the one with the highest average year-10 U wins. If several are within 0.01 points, the one using least AI wins. Monthly access, privacy and cash limits still apply.

Plans are chosen on separate random seeds, with income shocks reassigned between people, so the rule cannot see its own future.

## The privacy term
U had no cost for privacy below the hard limit. The "+ privacy" versions subtract 0.04 x total modeled privacy cost from the freedom outcome, so U still has seven dimensions and weights that sum to one. 0.04 is what the model credits freedom per released hour, and Adaptive already trades one unit of privacy cost against one hour. It is an assumption with no external evidence, so 2x and 4x are also tested.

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
- **A positive Best plan gain is close to guaranteed.** The rule searches for the best option and Human-led is always one of them. The gain shows what good choices are worth inside this model. It is not evidence that AI helps.
- **The rule assumes the model is known and correct.** Real people do not have that. It is an approximate upper benchmark for fixed plans, not advice.
- Plans are fixed for ten years. A rule that revises them could do better.
- Every person's plans are tested while the rest of the network uses the same plan, a small approximation.
- The US run uses 2 planning seeds and the 1,000-person runs use 4. All v2 placeholders and uncalibrated assumptions carry over.

## Files
`results-*.csv` every policy, with the range over other random seeds; `plans-*.csv` share of people choosing each mode by activity.
