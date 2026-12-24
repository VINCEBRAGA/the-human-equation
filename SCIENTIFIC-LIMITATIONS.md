# Scientific scope, reproducibility and limitations

**The Human Equation is an exploratory data science education project, not an
empirically validated life prediction tool.** All 1,000 synthetic people and
outcomes are fictional. The ten-year simulations rely on constructed behavioral
rules and assumed utility functions.

- **What is demonstrated:** internal data consistency, reproducible code in an
  earlier same-environment comparison, synthetic scenario comparisons, and
  sensitivity to specific modeled inputs.
- **What is not demonstrated:** real-world causal effect, clinical/economic
  predictive validity, fairness, representative demographic samples,
  transportability across populations, independent peer review, or calibrated
  personal recommendations.
- **Decision methods:** “Adaptive” applies a local heuristic, not global
  lifetime optimization. “AI-Native” is a simplified parameterization; it does
  not establish truly novel AI-dependent activities. The five policies are
  illustrative interventions, not universal maturity stages.
- **Dependence and uncertainty:** random seeds are not independent human
  samples; relationships link individual outcomes. Differences within this
  simulation do not imply external confidence intervals. Model uncertainty can
  dominate random-seed variation.
- **Scientific audit:** see [the decision register](research/experiment_register.csv) for each experiment’s review state.
  Several original results are historically retained for transparency even
  when later robustness checks revise interpretation.
- **Safety and autonomy:** modeled privacy and cash constraints are limited
  proxies and cannot substitute for ethical or personal safeguards.
- **Distribution:** full 121 MB history SQLite DB is generated locally from
  source, rather than committed to GitHub. This source repository contains
  1,000 synthetic people, their relationship network and derived research data.
- **Licensing:** the original proprietary framework under `01-core-framework/`
  remains all rights reserved and is not relicensed by the beta.

Use all results to learn modeling and ask better questions, not to determine
real-world life choices without independent evidence.
