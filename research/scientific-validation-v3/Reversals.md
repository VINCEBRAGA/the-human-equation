# Six threshold crossings in the proposed US model

**26 December 2026 • AI technical review • Scientific approval pending**

The question is whether six headlines survive a change of synthetic population and model. All six cross the thresholds specified in [PR #51](https://github.com/VINCEBRAGA/the-human-equation/pull/51). Each needs a narrower interpretation. These replacements apply to the modeled comparisons in this review only. The archived results and review decisions remain unchanged.

## What moved

Each US entry is the unweighted mean of 20 cohort results, with 1,000 fictional adults per cohort. The final range is the minimum and maximum across cohorts under one specification. It does not measure uncertainty about the model or the human population. The first five rows use 50% as a descriptive threshold. Week 52 uses zero points on a 100-point scale. Crossing a threshold carries no test of statistical significance.

| Week and quantity | Original comparator | US initial | US revised | US final weights | Final range |
|---|---:|---:|---:|---:|---:|
| 13 · AI alternatives with no net time gain | 15.22% | 34.32% | 57.56% | 57.56% | 56.18–58.99% |
| 19 · More contact alongside a larger shortfall | 50.40% | 29.06% | 29.06% | 28.23% | 25.40–30.50% |
| 22 · Share of remaining nodes in largest component | 100.00% | 35.57% | 35.57% | 35.57% | 32.00–41.78% |
| 45 · AI-First faster than Human-led | 88.53% | 68.47% | 44.19% | 44.19% | 42.55–45.65% |
| 51 · Different fastest modes across activities | 23.50% | 60.18% | 75.22% | 75.22% | 72.13–77.92% |
| 52 · Adaptive minus Human-led at year ten | +0.958 | +1.550 | −0.201 | −0.230 | −0.270 to −0.195 |

The first column uses the comparator that PR #51 extracts from the original 1,000 profiles. Public materials may also cite corrected or alternative specifications. The US initial stage already uses US-specific adjustments for the integrated model. The stages change multiple assumptions and cannot identify isolated causal effects. All 20 final cohorts fall on the opposite side of the stated threshold from the original for each row.

Weeks 13, 45 and 51 include activities lasting at least 15 minutes a day under Human-led. The US cohorts have 2,359–2,476 eligible person-activities each. Daily net time saved equals the reduction in task duration minus daily checking minus one twentieth of setup time. PR #51 scales gross duration savings by 0.441 in the revised task table. These time comparisons exclude subscription prices.

## Proposed replacement copy and reasons

### 13 · Limit the time horizon

> When we spread setup over 20 days, 57.6% of eligible AI task alternatives in the revised US simulation saved no net time. The original comparison gave 15.2%. Longer use or different checking costs could change the result.

Each eligible activity contributes three AI alternatives. The threshold crossing occurs with the smaller assumed time savings. Zero net savings is included. This does not estimate how often people adopt AI or whether a purchase pays for itself.

### 19 · Describe the imposed scenario

> We modeled more contact alongside less meaningful contact. In the revised US simulation, 28.2% of fictional adults had both more contact and a larger gap between their modeled needs and meaningful contact. In the original example the figure was 50.4%.

The model adds 0.15 to volume and subtracts 0.15 from meaningful contact before bounding both. The majority disappears in the initial US cohorts. The original result only exceeded half by 0.4 percentage points. The shortfall is a constructed score. No participant reported loneliness.

### 22 · Report the starting network

> The largest connected group already contained only 39.3% of the simulated US network on average. After removing the tenth with the most links, the largest group contained 35.6% of those left. Everyone remaining in the original network was connected.

The starting share is an additional calculation. It ranges from 36.2% to 47.1%, below half in every US cohort **before** removal. Starting networks differ in how links are formed, even at similar average degree. The denominators are 1,000 before and 900 after removal. Do not attribute the difference between 100% and 35.6% to the removal alone, or claim this removal is worse than random removal without a comparison.

### 45 · Replace the adoption claim

> With no time penalty for privacy, AI-First saved more time than doing the task without AI for 44.2% of eligible activities in the revised US simulation. The original comparison gave 88.5%.

The test is strictly positive net time for one mode versus Human-led. It does not rank all modes or observe privacy preferences. The reversal appears when the revised duration savings are used. No behavioral adoption rate can be inferred.

### 51 · Distinguish using AI selectively from mixing AI modes

> In the revised US simulation, 75.2% of eligible profiles had different fastest approaches for different activities, counting doing a task without AI as one approach. Only 27.0% had at least two different AI modes among their fastest choices.

The first measure crosses half in the initial US cohorts. The second is a new check using identical per-activity winners, excluding Human-led when counting distinct winners. It ranges from 24.4% to 29.5%. Both measures restrict the denominator to 836–876 profiles per cohort with at least two eligible activities. The rule takes the first maximum on ties. Different selected modes need not imply a unique optimum or an observed preference. The original 23.5% applies only to the first measure.

### 52 · Name the comparator and the assumptions

> In the revised US scenario, Adaptive averaged 0.23 points below Human-led after ten simulated years. In a favorable scenario with free AI, half the saved work time kept for personal use and a stronger assumed health link, it averaged 0.12 points above. The model does not establish which approach improves real lives.

The original +0.958 is the V1 reference comparison. The corrected V2 result on the original sample is already slightly negative. The PR #51 label therefore describes a crossing relative to V1. It does not show a new sign change against V2 or evaluate the four-times-fee example. In the US sequence, V2 with privacy gives +0.258 and allocating only 10% of saved work time to personal use changes it to −0.234 before the flat fee, health and priority changes. The retained-time share is a scenario assumption. The central billing model charges $20 once per month with an AI choice while using a $5 proxy for each activity during selection.

## Reproduction and limits

Use a separate trusted checkout of [71a7e2e9da418018f161ec71e57c0d1a6fde6217](https://github.com/VINCEBRAGA/the-human-equation/tree/71a7e2e9da418018f161ec71e57c0d1a6fde6217) with original line endings. Inspect the linked model code and scripts before running locally. From the directory containing these two review scripts, substitute the path to that checkout.

```sh
python -B replay_six.py /path/to/pr51
OPENBLAS_NUM_THREADS=1 python -B replay52.py /path/to/pr51
```

The review used NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. It read pinned files through GitHub. It did not require individual survey records.

- [Source tables and model](https://github.com/VINCEBRAGA/the-human-equation/tree/71a7e2e9da418018f161ec71e57c0d1a6fde6217/science-us-v2) include the 1,040 cohort rows, 52 comparison rows, parameter settings and sensitivity variants. Recalculated means, extrema and status labels agreed within table precision. A strict crossing takes precedence over the 25% relative change rule. Counts were 28 within tolerance, 18 other size changes and six crossings.
- The first script regenerates 20 synthetic cohorts with seeds 3000–3019 using the repository generator and priority calibration. Separate calculations of weeks 13, 19, 22, 45 and 51 matched all 300 saved stage values to six decimals. The network calculation preserves isolates and breaks degree ties in encounter order. The two additional measures above are exploratory.
- The second script reuses the proposed simulator with shock seed 2034. All 20 final week 52 values matched to six decimals. This checks reproducibility under a single shock sequence. It cannot validate the implementation independently or show robustness across shock seeds.
- Inspect [task definitions](https://github.com/VINCEBRAGA/the-human-equation/blob/71a7e2e9da418018f161ec71e57c0d1a6fde6217/science-us-v2/headlines.py#L25-L35), [contact scenario](https://github.com/VINCEBRAGA/the-human-equation/blob/71a7e2e9da418018f161ec71e57c0d1a6fde6217/science-corrections2/run.py#L12-L16), [graph removal](https://github.com/VINCEBRAGA/the-human-equation/blob/71a7e2e9da418018f161ec71e57c0d1a6fde6217/science-execution/run.py#L20) and [scenario sequence](https://github.com/VINCEBRAGA/the-human-equation/blob/71a7e2e9da418018f161ec71e57c0d1a6fde6217/science-us-v2/run.py#L37-L66).
- The original baseline and other scenario variants were read from submitted outputs. Neither the full 52-experiment simulation nor all alternative specifications were rerun. Before a public scientific claim, have a qualified reviewer assess the thresholds, eligibility sensitivity, graph counterfactuals and multiple independent shock sequences. Keep these results labeled synthetic.
