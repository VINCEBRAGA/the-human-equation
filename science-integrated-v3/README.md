# Aligned decision rule for Adaptive

The existing Adaptive rule picks modes with a monthly proxy score that differs from U, the value it is judged on. This folder tests a rule that aims at U directly. `science-integrated/` and `science-integrated-v2/` are unchanged. All people are fictional, and these are model outputs, not findings about real lives. Independent review: pending.

Run from the repository root (needs `science-integrated-v2/`, numpy and pandas on Linux or macOS):

    python science-integrated-v3/run.py original   # about 4 minutes
    python science-integrated-v3/run.py us         # about 4 minutes

## The rule
Each person picks one plan at the start: a preferred mode for work, learning, social and care. All 256 combinations are simulated and the one with the highest average year-10 U wins. If several are within 0.01 points, the one using least AI wins. Monthly access, privacy and cash limits still apply.

Plans are chosen on separate random seeds, with income shocks reassigned between people, so the rule cannot see its own future.

## Mean gain over Human-led, points out of 100
| Model | Existing rule | Aligned rule | Behind Human-led, existing | Behind, aligned |
|---|---|---|---|---|
| Original model, 1,000 people | +0.96 | +1.65 | 28.2% | 2.4% |
| v2, 1,000 people | -0.07 | +0.17 | 48.5% | 1.6% |
| v2 with 10% work saving, 1,000 people | +0.25 | +0.57 | 35.1% | 1.8% |
| v2, US 10,000 | +0.29 | +0.38 | 18.4% | 3.5% |

"Behind" means more than 0.01 points below Human-led. In v2 the aligned rule gains more while using AI less: adoption falls from 34% to 14% (US: 9% to 6%).

## How to read this
- **A positive gain is close to guaranteed.** The rule searches for the best option and Human-led is always one of them. The gain shows what good choices are worth inside this model. It is not evidence that AI helps.
- **The rule assumes the model is known and correct.** Real people do not have that. It is an approximate upper benchmark for fixed plans, not advice.
- **Privacy is only a hard limit here.** The existing rule also penalized privacy costs below the limit. U has no privacy term, so the aligned rule ignores them.
- Plans are fixed for ten years. A rule that revises them could do better.
- Every person's plans are tested while the rest of the network uses the same plan, a small approximation.
- The US run uses 2 planning seeds and the 1,000-person runs use 4. All v2 placeholders and uncalibrated assumptions carry over.

## Files
`results-*.csv` every policy, with the range over other random seeds; `plans-*.csv` share of people choosing each mode by activity.
