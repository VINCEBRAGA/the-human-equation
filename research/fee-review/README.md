# Experiment 52 · When more wins still mean a lower average

**Draft for scientific review.** On the original 1,000 fictional profiles, Adaptive has a lower mean ten-year score than Human-led in all 20 additional seeds at every fee tested. Whether a majority finishes ahead depends on both the fee and the scoring rule.

At four times the standard fee, the baseline V2 model gives 10,227 gains and 9,773 losses across 20,000 paired comparisons. The average gain is 0.114 points and the average loss is 0.788 points. This imbalance explains why a winning share of 51.135% coexists with a mean difference of −0.327 points. The same profiles recur in each seed.

## Twenty additional seeds

All differences are Adaptive minus Human-led on a 100-point scale. Intervals describe Monte Carlo uncertainty in the mean under fixed model assumptions. A majority means more than 500 of the 1,000 profiles finish strictly ahead within a seed.

| Scoring rule | Fee | Mean difference | 95% simulation interval | Ahead | Seeds with majority |
|---|---:|---:|---:|---:|---:|
| V2 | 1× | −0.0696 | −0.0708 to −0.0684 | 50.015% | 10/20 |
| V2 | 2× | −0.1681 | −0.1694 to −0.1668 | 47.800% | 0/20 |
| V2 | 4× | −0.3268 | −0.3280 to −0.3256 | 51.135% | 20/20 |
| V2 | 8× | −0.4892 | −0.4909 to −0.4874 | 58.370% | 20/20 |
| V2 with privacy penalty | 1× | −0.1454 | −0.1468 to −0.1441 | 44.130% | 0/20 |
| V2 with privacy penalty | 2× | −0.2330 | −0.2344 to −0.2316 | 43.925% | 0/20 |
| V2 with privacy penalty | 4× | −0.3756 | −0.3766 to −0.3745 | 48.630% | 0/20 |
| V2 with privacy penalty | 8× | −0.5179 | −0.5197 to −0.5162 | 57.435% | 20/20 |

At 1×, the V2 winning share has a pointwise 95% interval of 49.713% to 50.317%. A stable majority cannot be claimed. At 4×, the paired change in winning share from adding the penalty is −2.505 percentage points (−2.691 to −2.319). At 8× in V2, winning comparisons gain only 0.062 points on average while losing comparisons lose 1.262. The higher winning share does not imply that higher fees help. Fees affect affordability, the Adaptive selection rule and cash deductions.

## Design and limitations

- The [baseline](https://github.com/VINCEBRAGA/the-human-equation/tree/0e1f4e8f45e4ec8cfe66c0b2f19a7f22a3779a5c) is the current claim for [experiment 52](../experiment_register.csv) at that revision. The [test](test_sweep.py) checks its review digest. This supplement is separate from the evidence bound to that historical digest. Incorporating it in publication copy requires a refreshed digest and a new decision.
- The [V2 engine](../../science-integrated-v2/run.py) applies all three corrections. The work-saving scale stays at 0.5209. Efficiency is one, monthly outage probability is 4% and access stays at baseline. Multiply each task fee by 1, 2, 4 or 8. These settings cover the original fee levels, holding outage and access fixed. This study excludes the US population and the personal plan search.
- Both variants enforce identical privacy limits. The second also subtracts 0.04 times total selected privacy cost from the freedom score before clipping, using [the existing privacy function](../../science-integrated-v3/run.py). This is an assumed valuation, with no measured human privacy preference supporting that coefficient.
- The original three seeds 2034–2036 serve as reproduction checks. At 4× they give 1,535 wins out of 3,000 in V2 and 1,456 with the penalty. The 1× and 4× results for both variants match the original [V2 table](../../science-integrated-v2/results.csv) and [scenario table](../../science-evidence/data/scenario.csv) at their reported precision.
- Estimate the additional results separately using seeds 2037–2056. These overlap the earlier V1 follow-up, so avoid pooling them as independent evidence across versions. Use the same shocks for policies and settings within seed. Ignore differences within 10⁻⁹ points when counting wins and losses. No ties occurred in the additional runs.
- For each seed take the mean paired difference and the share ahead. For either statistic or its paired change, the interval is the mean across seeds plus or minus the 97.5th percentile of Student's t with 19 degrees of freedom times the sample standard deviation divided by √20. These exploratory intervals are pointwise. They exclude model uncertainty and population sampling. No causal, real-world or policy recommendation follows.

## Reproduction

Use Python 3.12 and [the reference environment](../environment.txt). Run from the repository root. The distribution check restores the original V5 data. The input checksums bind the engine, reference results, profiles and database. The script uses the original model in memory and checks accounting and privacy constraints on each run.

```bash
python publication_verify.py
OPENBLAS_NUM_THREADS=1 python -B research/fee-review/sweep.py --workers 2 --output /tmp/he52
python -B research/fee-review/test_sweep.py -v
cmp /tmp/he52/paired.csv research/fee-review/paired.csv
cmp /tmp/he52/summary.csv research/fee-review/summary.csv
```

[Paired results](paired.csv) contain 184 rows across two scoring rules, four fees and 23 seeds. The signed loss sum is negative. The mean difference equals the signed sum of gains and losses divided by 1,000 up to tie tolerance. In [the summary](summary.csv), original columns cover three seeds, while the other estimates cover the additional 20. The change columns compare each fee with 1× within the same scoring rule. Floating-point last digits can vary across platforms.
