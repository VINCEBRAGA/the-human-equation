# What the beta measures

The Human Equation beta is an educational simulation about individual priorities, allocation of time and AI use. It illustrates the consequences of assumptions. This implementation note describes the public code and does not redefine the proprietary framework.

## Unit and objective

A profile is one fictional adult in a fixed network of 1,000. Each month for 120 months, the integrated model computes seven bounded indices and a score U = Σ wᵢ xᵢ. Nonnegative weights sum to one after age adjustments. The dashboard multiplies U by 100. A point is one hundredth of model utility. It has no external wellbeing calibration.

| Dimension | Integrated proxy |
|---|---|
| Meaning | Purpose moves toward a mixture of connection and mean skill |
| Money | Capped log of one plus positive reserves in months of income, divided by three |
| Wellbeing | Health evolves with rest, age and simulated noise |
| Connection | Support, personal attention and weighted neighboring connection |
| Growth | Mean skill after practice, decay and delegation |
| Freedom | Autonomy plus time released minus reliance on delegation |
| Contribution | Social hours divided by four, capped at one |

Social time affects multiple outcomes. The slider exercise changes baseline weights locally. It does not regenerate monthly trajectories. Synthetic, correlated people and three repeated seeds cannot establish population confidence intervals.

## Decision rule

[Integrated code](science-integrated/run.py) compares four fixed policies with fallback and one adaptive policy. Each month, four activities can use different modes. The local score rewards feasible time savings and penalizes fees, privacy costs and delegation. Adaptive maximizes this proxy for each activity. It has no foresight. Lost availability, budget limits and privacy exclusions can force a human fallback.

The gross savings factors are 0, 0.15, 0.30 and 0.25 before efficiency and digital capability. At age 67, work hours halve and income falls to 65% while baseline task fees persist. These are scenario choices. AI-Native does not simulate genuinely new forms of activity.

## Checks and falsification

Use matched person and seed identifiers. At reference efficiency, compare Adaptive against Human-led. Report the mean, fraction ahead and number ahead in every seed. Hold fees fixed when testing access. Change one retirement rule at a time before interpreting age effects.

[Additional scenarios](research/assumption_tests.py) test the joint retirement rule and a higher AI-Native savings factor. If a ranking reverses, restrict the claim to the original parameters. For external validity, predefine observed measures, compare independent cohorts and networks, check calibration and subgroup errors, and obtain independent review before making empirical claims.
