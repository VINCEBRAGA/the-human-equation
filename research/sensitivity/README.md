# How sensitive are the six priority findings?

**For scientific review.** These checks use the same 1,000 fictional profiles as the original experiments. They test how conclusions change within the simulation. They provide no evidence that a policy works for real people. The [publication register](../experiment_register.csv) remains unchanged.

| Experiment | Result that matters for the draft |
|---|---|
| 6 | At the original budget the median optimal number of goals changes from two to one when the gain curve changes. |
| 17 | Sampling recovers the exact leader once in 20 runs. Recomputing all paths after removing 5% of links retains that leader in eight of ten runs. |
| 30 | The weakest skill is the unique best choice for 902 profiles under equal assumptions. Giving one skill double weight and twice the improvement reduces that count to 356–426. |
| 36 | With both demand models and both measures of downside, the ranking reverses between correlations 0.25 and 0.50 on the tested grid. |
| 40 | The advantage of 10% exploration shrinks after a midpoint swap in reward rates. Its interval then includes zero. |
| [52](../fee-review/README.md) | At fourfold fees, counting a privacy penalty in the final outcome changes the fraction ahead from 51.135% to 48.630%. The mean stays negative. |

## 6 · What changes the preferred goal count?

Hold overhead at 0.08 per active goal. For each possible count k, take the k largest positive weights. A swap to a larger weight cannot lower utility for the same effort. With budget B the active efforts sum to b = B − 0.08k. Skip nonpositive budgets. For a fixed support, strict concavity implies equal weighted marginal gains at the interior optimum.

- With gain 1 − exp(−x), allocate xᵢ = log(wᵢ) − mean(log(w)) + b/k.
- With gain log(1 + x), allocate xᵢ = (b + k)wᵢ / sum(w) − 1.

Use the active weights in each formula. Discard nonpositive efforts and compare smaller supports separately. The two functions have the same initial slope. The logarithm is unbounded, so this comparison is limited to the budgets tested. Compare counts within each curve. Average utility levels from different functions have different interpretations.

| Budget | Exponential median, equal → flexible | Profiles changing count | Log median, equal → flexible | Profiles changing count |
|---:|---:|---:|---:|---:|
| 0.5 | 1 → 1 | 0 | 1 → 1 | 0 |
| 1 | 2 → 2 | 89 | 1 → 1 | 43 |
| 2 | 2 → 3 | 234 | 2 → 2 | 231 |

[All six scenarios](goals.csv) use the smaller count on exact ties. The test also compares two-goal solutions with a dense effort grid.

## 17 · Sampling versus missing links

[Exact betweenness](exact.csv) on the undirected, unweighted graph places P0109 first. Sampling 100 source vertices without changing the graph gives median top-ten overlap of 3/10 and median Spearman correlation 0.711 over seeds 42–61. Only one sample identifies P0109 as the leader.

For each of seeds 7101–7110 remove a uniform subset of 75 or 374 of the original 7,489 edges without replacement. Then recompute betweenness using all 1,000 vertices as sources. At roughly 1% removal, P0109 leads in 10/10 runs and median overlap is 9/10. At roughly 5%, the corresponding results are 8/10 and 8/10. All graphs remain connected. These are two different perturbations. The observed frequencies describe the tested seeds and cannot quantify real missing-link bias. [All rankings by run](network.csv)

## 30 · When does improving the weakest skill win?

Use the weighted geometric mean exp(sum(wᵢ log(max(skillᵢ, 10⁻⁶)))) with normalized weights. Each candidate raises one skill by 0.05 up to one. Rotate a favored column through all eight alphabetically ordered skills. Double its weight, its increase, or both. Count a strict win if a minimum-baseline skill is the sole maximizing choice. Include every minimum in a baseline tie. Gains within 10⁻⁸ plus 10⁻⁵ times the absolute maximum gain count as tied.

| Change | Range of unique wins among 1,000 |
|---|---:|
| Equal weights and improvements | 902 |
| Double one weight | 582–613 |
| Double one improvement | 620–651 |
| Double both for the same skill | 356–426 |

The range covers eight choices of favored skill. It is a deterministic sensitivity range. Unequal increments compare different amounts of improvement without estimating cost. [All 25 scenarios](skills.csv)

## 36 · Lower-tail outcomes under two shock structures

Compare equal allocation across eight skills with concentrating on the strongest skill. For each profile compute its 10th percentile and the mean of its 40 lowest payoffs among 400 draws. Average each statistic across profiles and subtract the specialist result from the diversified result. A positive gap favors diversification.

| Pairwise correlation | Mixture P10 gap | Mixture bottom-10% mean gap | Gaussian copula P10 gap | Gaussian copula bottom-10% mean gap |
|---:|---:|---:|---:|---:|
| 0 | +0.0537 | +0.0657 | +0.0543 | +0.0662 |
| 0.25 | +0.0309 | +0.0164 | +0.0214 | +0.0249 |
| 0.50 | −0.0073 | −0.0143 | −0.0043 | −0.0018 |
| 0.75 | −0.0325 | −0.0278 | −0.0264 | −0.0206 |
| 1 | −0.0460 | −0.0348 | −0.0456 | −0.0343 |

The original mixture gives all skills the same uniform draw with probability ρ and independent draws otherwise. The alternative uses a shared normal factor with loading √r and independent residuals with loading √(1−r). Transform each normal variate with its standard normal CDF, then scale to [0.1, 1]. The latent correlation r = 2 sin(πρ/6) yields Pearson correlation ρ after transformation. The structures use separate draws, so endpoints differ slightly. At ρ = 0.5 the bottom-tail gap is much smaller under the Gaussian copula. The grid does not locate an exact crossover. [400 seed summaries](demand.csv) · [Intervals](tails.csv)

## 40 · What if reward rates change?

The two options each pay one on success. Their initial probabilities are 0.3 + 0.4 times learning and digital capability respectively. Exchange the probabilities after decision 60 of 120 for every profile while keeping previously learned counts and rewards. Within seed use the same random numbers for the stationary and swapped versions, including greedy and exploratory policies. The greedy policy breaks exact ties in favor of the first option.

| Exploration | Stationary gain vs greedy | Midpoint swap gain vs greedy | Paired change with 95% interval |
|---|---:|---:|---:|
| 10% | +0.1664 | +0.0173 | −0.1491 [−0.1711, −0.1271] |
| 30% | +0.1054 | +0.0634 | −0.0421 [−0.0663, −0.0178] |

All differences are percentage points. The 10% swap interval is [−0.0023, +0.0369]. An illustrative ±0.10 percentage-point band corresponds to one success per 1,000 decisions. Both swap intervals lie within it. This threshold was selected for illustration after seeing results. A confirmatory equivalence claim requires an independently justified margin and fresh runs. The single abrupt swap cannot establish behavior under gradual drift. [200 seed summaries](reward.csv) · [Intervals and paired changes](exploration.csv)

## Review and reproduction

The unit of uncertainty is one random seed, keeping the profile population fixed. For experiments 36 and 40 the pointwise 95% intervals are mean ± t(0.975, n−1) times the sample standard deviation across seed summaries divided by √n. Seeds 6001–6040 and 5001–5100 deliberately replay the original settings alongside the alternatives. These exploratory intervals exclude parameter uncertainty, population sampling, finite-draw quantile bias and multiple-comparison adjustment.

[Claim digests](claims.json) identify the six original register entries under review. The tests flag a mismatch if a registered claim changes. These supplemental files are separate from the historical review digest. Any later editorial adoption should include the new evidence in the register's inputs, rebuild the digest and obtain independent review before founder approval.

From the repository root use Python 3.12 and [the pinned environment](../environment.txt). The distribution verifier restores V5. Run the following commands to compare a fresh calculation with the stored tables.

```bash
python publication_verify.py
export OPENBLAS_NUM_THREADS=1
python -B research/sensitivity/network.py --workers 2 --output /tmp/he-check
python -B research/sensitivity/study.py --output /tmp/he-check
for f in research/sensitivity/*.csv
do
    cmp "$f" "/tmp/he-check/$(basename "$f")" || exit 1
done
python -B research/sensitivity/test_study.py -v
python -B research/fee-review/test_sweep.py -v
python -B research/review/test_review.py -v
```

For the separate Experiment 52 replay use [the fee study instructions](../fee-review/README.md). Floating-point last digits can vary across platforms. Investigate any mismatch before revising stored evidence.
