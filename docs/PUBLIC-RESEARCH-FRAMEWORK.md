# Public research framework — working specification

Status: proposed alignment for owner review; not a replacement for the proprietary core framework or an empirically validated theory.

## Purpose and scope
The Human Equation public research implementation explores how human priorities, circumstances, constrained resources and AI-use strategies interact in hypothetical scenarios. It is an educational computational laboratory for the general public, not a personal scoring, diagnostic or forecasting service.

## Central question and hypotheses
How might different values, resources, capabilities, relationships and AI choices shape modeled outcomes over time?
- H1 (mathematical): holding outcomes fixed, different nonnegative normalized preferences can produce different weighted utility.
- H2 (conditional): with equal feasible improvements, the dimension yielding the largest weighted gain need not be the weakest dimension.
- H3 (conditional): AI strategies can differ in outcomes across modeled circumstances, fees, access and efficiency; Adaptive is not guaranteed to dominate.
- H4 (conditional): aggregate mean differences and the fraction of matched runs benefiting can disagree.
These are working hypotheses about specified models, not claims about observed people. The first two follow from mathematical structure in relevant cases; the latter two require scenario comparisons. A failure or reversal limits interpretation rather than being hidden.

## Constructs and model layers
The baseline exercise uses U=100 sum(w_i*x_i), with x_i normalized baseline proxies and nonnegative weights summing to one. The integrated model uses separately evolving monthly proxies and weights; its display multiplies utility by 100. Neither index measures human worth or calibrated wellbeing.

| Dimension | Baseline proxy | Integrated proxy |
|---|---|---|
| Meaning | Purpose | Evolving purpose |
| Money | Capped log of reserves | Capped log of positive reserves |
| Wellbeing | Health | Health with rest, age and noise |
| Connection | Support | Support, attention and network connection |
| Growth | Learning | Mean skill |
| Freedom | Autonomy | Autonomy, released time and delegation |
| Contribution | Capped social hours / 4 | Capped social hours / 4 |

See [MODEL.md](../MODEL.md), [integrated model](../science-integrated/README.md) and [scientific limitations](../SCIENTIFIC-LIMITATIONS.md) for operational detail. Baseline priority changes do not regenerate the integrated simulation.

V4 generates the fictional population and network; V5 adds extensions. The integrated model compares Human-led, AI-Enabled, AI-First, AI-Native (a parameterized proxy) and Adaptive (local heuristic) across 120 months, three efficiency levels and three seeds. These are strategies, not maturity stages. The 52 experiments also include separate mathematical and synthetic demonstrations. Shared people and events make repeated runs dependent.

## Evidence and publication rules
Every public claim should specify the experiment, model, comparison, unit, assumptions and important limitation. Distinguish a mathematical implication, a conditional simulation finding, a robustness check and external empirical validation. Never promote the first three as the fourth. Show distribution alongside means where relevant. Keep historical revisions visible but use current metrics for current claims. No experiment is independently approved; a scoped educational candidate is not a publication approval.

## Evaluation
Check code reproducibility, data integrity, units, scenario matching and sensitivity; predefine competing hypotheses and failure conditions. External validation would require independently observed outcomes, representative sampling or explicit scope, calibration and subgroup checks, privacy protections and independent review.

## Relationship to original framework
The original core documents remain owner-controlled draft scaffolds. This working specification describes the implemented public research only and does not alter original rights, approve an official theory or claim ownership of new intellectual property.
