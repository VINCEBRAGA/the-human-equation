# Validation plan: does U track life satisfaction?

Status: **draft, not registered, no data examined.** Freeze it after scientific review and register it publicly before collecting or opening any data.

## Question
Do a person's own importance weights help predict how satisfied they are with life?

## Why equal weights are not a strong enough test
Rohrer and Schmukle (2018, [doi 10.1525/collabra.116](https://doi.org/10.1525/collabra.116)) tested this with 5,049 US adults and ten life areas:

| Score | Variance in life satisfaction explained |
|---|---|
| Equal weights | 48.37% |
| Group-average weights | 48.74% |
| Personal weights | 48.86% |

Personal weights edged past equal weights, but were not reliably better than giving everyone the same average weights (p = .49). Beating equal weights alone would not show that *personal* priorities matter. **U must also beat group-average weights.**

## Scores compared
1. **Equal:** plain average of the seven dimensions
2. **Group:** weighted by average importance, computed only on the tuning sample
3. **Personal (U):** weighted by each person's own importance, summing to one

Outcome: the five-item Satisfaction With Life Scale.

## Data
| Source | Use | Limits |
|---|---|---|
| New survey with consent | **Main test** | Needs ethics and privacy review first |
| 2016 PSID Wellbeing and Daily Life Supplement | Rehearse the analysis | Results are already published, so it cannot confirm anything. Its ten areas do not match our seven: growth, freedom and contribution have no direct equivalent |

Other public datasets need checking for both satisfaction and importance items before use.

**New survey items:** satisfaction with each of the seven dimensions (0 to 10), importance (share 100 points across the seven) and life satisfaction. Sharing points matters because, in the 2018 study, 72% rated family "extremely important", which left little room for differences. Exclude life satisfaction from the seven, and randomize question order.

## Sample
- **Tuning sample:** 500 people, for group weights and data checks only
- **Test sample:** 1,500 people, never used for tuning

In a simulation with a 0.70 correlation between scores and satisfaction, and a 0.98 correlation between competing scores, 1,500 people gave a standard error of about 0.5 percentage points of explained variance. If the true advantage is 2 points, the test should pass about 97% of the time. If it is exactly 1 point, about half the time. Recalculate after the tuning sample, before opening the test sample.

## Pass mark
On the test sample, U passes only if **both** hold against **each** of the other two scores:
1. it explains at least 1 percentage point more variance, and
2. the 95% bootstrap interval for the difference is above zero.

One point is a judgment about what is worth claiming. It is well above the 0.12-point gap between personal and group weights in 2018, so **a fail is the more likely result.**

## Rules
- One main analysis. Everything else is labeled exploratory.
- Drop only incomplete surveys and failed attention checks, using rules set in advance. Report how many.
- Publish the result either way, with code. Share data only as consent allows.
- Someone other than the model's authors runs or checks the final analysis.

## What happens next
| Result | Action |
|---|---|
| **Pass** | Say U tracks life satisfaction in this sample. Do not claim it predicts the future or that AI improves lives. Repeat in a second sample |
| **Beats equal, not group** | Say some areas matter more on average. Do not claim that personal weighting improves the score |
| **Fail** | Keep weights as a prompt for reflection. Remove any suggestion that U scores a life. The product can still launch as a reflection tool |

This tests how U relates to satisfaction at one point in time. It does not test the ten-year simulation or any effect of AI, which would need a separate study that follows people over time.
