# Model registry and utility sensitivity

The machine-readable [registry](model-registry.json) inventories the reference implementation. The integrated source is identified by its Git blob SHA; parameters are descriptive, not a new executable configuration. Changing the registry does not change the model. Review it against source whenever the reference implementation changes.

## Alternative utility specifications

For normalized outcomes x_i in [0,1] and nonnegative normalized weights w_i:

- Additive: U = sum(w_i x_i).
- Weighted geometric: U = product(x_i ^ w_i), with zero utility if any positive-weight outcome is zero; zero-weight dimensions are ignored.
- Bottleneck: U = min(x_i) over positive-weight dimensions. This is an illustrative noncompensatory rule, not a weighted substitute calibrated to preferences.

The dashboard compares these specifications on the same baseline profile or an equal feasible 0.1 improvement. It does not rerun integrated policies, infer preferences, or establish which utility specification is scientifically correct. Report changes in rankings as specification sensitivity, not human behavior.

## Validation roadmap

More seeds on the same network assess conditional Monte Carlo variation, not independent population uncertainty. Independent populations and networks require regeneration of compatible V4/V5 inputs. External validation requires independently collected observations and a prespecified evaluation protocol. None is implied by this registry.
