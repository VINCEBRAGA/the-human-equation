# Scientific reviewer pack

Thank you for considering this review. You should not have worked on these models. No earlier knowledge of the project is needed.

## What this is
The Human Equation is a public website that uses simulations of fictional people to help visitors think about priorities and AI use. It is not based on observed lives. The proposed position is an AI literacy and reflection tool.

We need to know whether the public wording is fair, and which results should be changed or removed.

## The model in brief
- Each fictional adult has scores from 0 to 1 on seven dimensions: meaning, money, wellbeing, connection, growth, freedom and contribution.
- Each has personal weights that sum to one. Their value is **U = sum of weight x score**, shown out of 100.
- A ten-year monthly simulation compares doing tasks yourself (Human-led) with four ways of using AI.

| Version | Folder | What it is |
|---|---|---|
| v1 | `science-integrated` | Original. Feeds the ten-year charts on the live site and dashboard, now labeled as v1 |
| v2 | `science-integrated-v2` | Counts social time once, fixes retirement, uses survey-based time savings |
| v3 | `science-integrated-v3` | Adds "Best plan", a rule that searches for the highest U, and a privacy cost |

| Mean gain over Human-led, points out of 100 | Adaptive | Best plan |
|---|---|---|
| v1, 1,000 people | +0.96 | +1.65 |
| v2, 1,000 people | -0.07 | +0.17 |
| v2 + privacy, 1,000 people | -0.14 | +0.14 |
| v2 + privacy, US-calibrated 10,000 | +0.27 | +0.37 |

Best plan can always choose Human-led, so its gain is almost guaranteed to be positive.

## Weaknesses we already know
1. **No outcome has been checked against real people.**
2. **Most coefficients are assumed**, including fees, skill loss, health and the privacy cost. See [ASSUMPTIONS.md](../ASSUMPTIONS.md).
3. **Published evidence questions personal weights.** Rohrer and Schmukle (2018, N = 5,049) found individual weights did no better than group-average weights. See the [validation plan](VALIDATION-PLAN.md).
4. **Meaning and contribution are fixed in v2**, so AI cannot change them. This is a placeholder.
5. **The 5.4% time saving is self-reported and covers paid work.** We apply the same scaling to learning, social and care time.
6. **How the original 1,000 people were generated is undocumented.**
7. **Skills converge.** In v1, average skill rises from 0.43 to 0.83 and most differences between people disappear.
8. **Saved work time is assumed to become free time.** Studies mostly point elsewhere, and dropping the assumption turns the Adaptive gain negative in both populations.
9. **One AI, Claude, wrote v2, v3, the claims review and this pack.** Please treat its conclusions as claims to test.

## Reproduce the results
From a clean copy, with Python 3.12 on Linux or macOS:

    python -m pip install -r research/environment.txt
    python publication_verify.py
    python research/verify_build.py
    python science-integrated/run.py               # seconds; rewrites its own result files
    python science-integrated-v2/run.py            # about 4 minutes
    python science-integrated-v3/run.py original   # about 10 minutes
    python science-integrated-v3/run.py us         # about 12 minutes

`git diff` should then show no meaningful change to the results.

## Questions for you
1. Are U and its seven dimensions a reasonable basis for reflection? For anything more?
2. Are the three v2 fixes right? Is anything else wrong that would change a conclusion?
3. Is the privacy term sensible, and is 0.04 defensible?
4. Do you agree with the [claims review](CLAIMS-REVIEW.csv)? Start with weeks 5, 37, 49, 51 and 52.
5. Could a visitor take any wording as a prediction, diagnosis or advice?
6. Is the validation plan a fair test? What would you change before data is collected?

## What to send back
Record decisions for each experiment in the [review register](../research/review/README.md), which explains the steps and ties each approval to the exact evidence.

For each question: your answer, the evidence, and whether it must be fixed before release, should be fixed, or is optional. Please add your name, relevant experience, any conflict of interest, the commit you reviewed and the date. "Do not release" is a useful answer.
