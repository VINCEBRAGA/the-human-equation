# Scientific review of the 52 simulations

The [experiment register](../experiment_register.csv) gives the current decision for each experiment. All 52 histories started empty. A correction, a successful run or an editorial classification grants no publication rights. The calculations use fictional inputs and cannot estimate a treatment effect or predict a real person's outcome.

The scientific baseline is [9b1c626](https://github.com/VINCEBRAGA/the-human-equation/tree/9b1c626cbd9b19fcc32eaaa7858648953d7f85b2). The branch preserves the [mobile changes in PR 39](https://github.com/VINCEBRAGA/the-human-equation/pull/39). The 175 original metric values remain in order, including historical results. Filter on `current_batch` for the latest original comparison. Supplementary results stay separate in [results.json](results.json) and the three seed tables. The unchanged 28 drafts retain their previous limitations and next actions. The status column describes this review's scope. For outstanding scientific work, read the limitation and next action together with the [earlier assessment](https://github.com/VINCEBRAGA/the-human-equation/blob/9b1c626cbd9b19fcc32eaaa7858648953d7f85b2/science-release/quality_gate.csv).

See the [follow-up tests of all six priority findings](../sensitivity/README.md) for the alternative assumptions, replication files and limits.

## Six priority analyses

### 6 · Goal allocation

For positive weights maximize the sum of wᵢ(1 − exp(−xᵢ)) subject to sum(xᵢ) + kh ≤ 1 with k active goals and overhead h per active goal. Swapping an allocated lower weight for a higher one cannot reduce the objective. Sort weights, then enumerate k from 1 through 7. On each support strict concavity and equal marginal gains give xᵢ = log(wᵢ) − mean(log(w)) + 1/k − h, with the mean over that support. Discard solutions with nonpositive effort because a smaller support already covers the boundary. Compare to equal effort using the same overhead. Ties go to smaller k.

| Overhead | Median under equal effort | Median allowing unequal effort | Counts changed among 1,000 |
|---|---:|---:|---:|
| 0 | 2 | 3 | 591 |
| 0.02 | 2 | 2 | 276 |
| 0.08 | 2 | 2 | 89 |
| 0.15 | 1 | 1 | 6 |
| 0.25 | 1 | 1 | 0 |

### 17 · Network intermediaries

The unweighted undirected graph uses 1,000 vertices. Exact normalized shortest-path betweenness peaks at P0109 (0.006531). Sampling 100 sources with seed 42 puts P0319 first (0.009557). Spearman rank correlation is 0.702 and the top tens share three names. Use the exact calculation for this graph. One sample illustrates instability but cannot estimate a ranking error rate.

### 30 · Weakest skill

Increase one of eight skills at a time by 0.05 up to one. A maximizer matches the best gain within absolute tolerance 10⁻⁸ plus relative tolerance 10⁻⁵ times the absolute best gain. A zero tie has best gain within 10⁻⁸ of zero. With equal exponents, a fixed uncapped positive increment gives a larger proportional gain at a smaller starting value. Tie counts depend on the cap, ties in baseline skills and numerical tolerance.

| Objective | Unique win | Positive tie | Zero tie | Outside best set |
|---|---:|---:|---:|---:|
| Arithmetic | 0 | 1,000 | 0 | 0 |
| Geometric | 902 | 98 | 0 | 0 |
| Maximum | 0 | 0 | 60 | 940 |

### 36 · Dependence of shocks

Average the individual 10th percentile over profiles. Use 40 matched seeds (6001–6040) with 400 scenarios per seed. With probability ρ all eight skills receive one common uniform draw on [0.1, 1]. Otherwise each receives an independent draw. This mixture preserves the marginals and gives pairwise correlation ρ. The original chart uses 200 independent scenarios. With a common shock the exact population quantile of the shock is 0.19. Multiplying by each profile's strongest or average skill gives average cutoffs 0.12621 and 0.08159 respectively. The finite-draw estimates include quantile estimation error.

| ρ | Diversified minus specialist | Pointwise 95% Monte Carlo interval for mean |
|---:|---:|---:|
| 0 | +0.05373 | +0.05259 to +0.05487 |
| 0.25 | +0.03086 | +0.02880 to +0.03292 |
| 0.50 | −0.00731 | −0.00972 to −0.00489 |
| 0.75 | −0.03254 | −0.03468 to −0.03040 |
| 1 | −0.04598 | −0.04703 to −0.04492 |

The sign switches between sampled settings. No exact crossover or universal risk ranking follows. [Seed results](seeds-36.csv)

### 40 · Exploration

Run 120 decisions per profile with stationary probabilities 0.3 + 0.4 times learning or digital capability. Hold potential outcomes, exploration draws and random choices fixed across policies within each of 100 new seeds (5001–5100). Against greedy choice, 10% exploration gains 0.1664 percentage points on average (95% interval 0.1418 to 0.1911, 90 wins, 1 tie). At 30% the gain is 0.1054 points (0.0775 to 0.1333, 69 wins). No practical equivalence margin was specified. [Seed results](seeds-40.csv)

### 52 · Magnitudes, frequency and model choice

Compare Adaptive minus Human-led after ten years at baseline efficiency on the original 1,000 profiles. At four times the V1 fees, 1,724 of 3,000 pairs across seeds 2034–2036 gain, yet the mean is −0.01219 points on a 100-point scale. In 100 additional matched seeds (2037–2136) the mean gap is −0.01632 points (95% interval −0.02236 to −0.01029). The mean winning share is 56.796% (56.616% to 56.976%). Every new seed has a winning majority, but 72 have a negative mean. The table includes gains and losses separately to audit the difference. [Seed results](seeds-52.csv)

At reference fees on these same profiles the [version comparison](../../science-integrated-v2/results.csv) gives +0.957574 points in V1 and −0.068375 in V2. V2 changes social accounting, retirement and assumed time savings. This comparison reads the existing version table. The earlier fourfold-fee rerun used the frozen V1 engine only. The [V2 fee study](../fee-review/README.md) compares four fee levels with and without an additional privacy penalty. Keep the separate 10,000-profile study out of this comparison.

For 36, 40 and 52 each independent seed contributes a single paired summary. Intervals are mean ± t(0.975, n−1) × sample SD / √n across seeds, conditional on fixed parameters and profiles. These exploratory pointwise intervals exclude population, specification and calibration uncertainty. They carry no simultaneous coverage guarantee across settings. Repeated fictional profiles do not increase the number of independent human observations.

## Eighteen corrections

The [editorial source](../../editorial/review.csv) contains the revised finding, limitation, source and next action. Both research views retain the original chart measurements.

| Experiment | Scientific correction |
|---|---|
| 3 | Distinguish across-group ratios from equal-savings comparisons. |
| 8 | Distinguish ratio of means from mean of ratios and disclose unused budget. |
| 9 | Name the three included time categories. |
| 11 | Compare day 28, day 42 and the final-week average. |
| 16 | Use digital capability consistently. |
| 19 | Separate contact volume from the modeled shortfall. |
| 20 | Expose the overlap between selection and scoring criteria. |
| 21 | Show all four capped means and both interaction contrasts. |
| 24 | Define chosen-class confidence, accuracy and denominator. |
| 26 | Specify both components of the effort multiplier. |
| 28 | Describe a one-time sensitivity test without an aging claim. |
| 29 | Identify the outage comparator and skill proxy. |
| 33 | State the inverse price rule explicitly. |
| 35 | Specify the average positive skill deficit. |
| 38 | Separate held-out Brier scores from all-profile calibration. |
| 42 | Limit the gain to immediate refusal. |
| 46 | Compare the noisy and noise-free outcomes. |
| 48 | Separate donor losses, other gains and aggregate utility. |

## Recording a decision

1. Review the exact draft, evidence, code and limitations. Copy the experiment's `review_digest` from [the generated register](../experiment_register.csv). Record independent scientific review and founder sign-off separately. The two-role sequence follows the project's independent review practice.
2. In a review branch append one object to that experiment's list in [register.json](register.json). Preserve earlier events. Use the seven fields below and only public evidence suitable for this repository. Check the prior ledger with `python research/review/check_history.py BASE_COMMIT` before accepting any register change.
3. Rebuild the release and dashboard, run the tests and inspect the diff. The stored register is an input. No generator writes it. A hold or revocation clears the approval sequence. Changed evidence marks a past decision stale until reviewed again. Shared changes can invalidate all decisions. A founder approval requires a preceding scientific approval for the same digest. No status change publishes a post or deploys a site.
4. Verify reviewer identity, independence and the referenced decision in GitHub before accepting a change. The offline parser checks structure and sequence only. Anyone with write access could type a username. Git history and human review are essential controls.

| Field | Contents |
|---|---|
| role | scientist or founder |
| person | Independent GitHub username for scientist, VINCEBRAGA for founder |
| decision | approve, hold or revoke |
| utc | UTC timestamp YYYY-MM-DDTHH:MM:SSZ, strictly increasing within one history |
| digest | 64 lowercase hexadecimal digits copied from the reviewed row |
| evidence | HTTPS link to the public review decision |
| reason | Specific rationale including scope and any conditions |

Each digest binds the editorial row, experiment chart and all corresponding source result rows plus shared simulation inputs, model code, version data, review code and supplemental evidence listed in [register.py](register.py). Derived outputs and decision histories are excluded from their own digest.

## Reproduction

Use Python 3.12 with [the pinned packages](../environment.txt) from the repository root. The first command restores V5 after checking the distribution. The replay writes outside the tracked results. The fee experiment checks the frozen V1 engine checksum before changing loop ranges, fees and policy selection in memory.

```bash
python publication_verify.py
OPENBLAS_NUM_THREADS=1 python research/review/analyze.py --output /tmp/he-review
for f in results.json seeds-36.csv seeds-40.csv seeds-52.csv
do
    cmp research/review/"$f" /tmp/he-review/"$f"
done
python -B research/review/test_review.py -v
python research/verify_build.py
```

For an accepted change, rebuild with `python human-equation-release/build_release.py` then `python dashboard/build.py`. Review the resulting changes before updating affected entries in SHA256SUMS and rerunning the checks. Floating-point last digits can vary across libraries or platforms. Investigate differences before updating evidence.
