# US population, corrected models (v2)

All 52 experiments rerun on 20 US-calibrated populations of 1,000 fictional adults, before and after three corrections to the core model. Baseline commit: `e35a2bc`. Nothing in the existing folders, dashboard or published drafts is changed.

**These are model outputs, not findings about real people. Prepared by Claude, which also wrote earlier versions. Independent review: pending.**

## Result
With all three corrections, no AI strategy beats Human-led on average. Adaptive falls from +0.26 to **-0.20 points out of 100** (range across populations -0.24 to -0.17) and is ahead for 22% of people.

| Core model, mean over 20 populations | Adaptive gain | Ahead |
|---|---|---|
| Original model, US people | +1.55 | 75% |
| v2 + privacy (starting point) | +0.26 | 70% |
| + saved work time | -0.23 | 22% |
| + flat fee | -0.20 | 20% |
| + connection to health (**corrected model**) | **-0.20** | **22%** |

The saved-time correction decides the sign. The connection link barely matters, because AI hardly changes connection in this model.

| Headline of the 52 experiments, against the original 1,000 | Count |
|---|---|
| Holds within 25% | 29 |
| Size changes by more than 25% | 17 |
| Reversed (crosses its zero, equal or 50% mark) | 6: weeks 13, 19, 22, 45, 51, 52 |

Week 24 also deserves care: its 7-point overconfidence gap falls to about zero, because the US database generates calibrated forecasts. See `experiments.csv`.

## The three corrections
| Correction | Central value | Range tested | Evidence |
|---|---|---|---|
| Share of saved work time a person keeps | 10% | 0% to 50% | About 80% of Danish workers moved saved time to other job tasks, under 10% to breaks or leisure (Humlum and Vestergaard 2025, https://bfi.uchicago.edu/wp-content/uploads/2025/04/BFI_WP_2025-56-3.pdf). US time diaries link AI exposure to longer work hours (Jiang and others 2025, https://www.nber.org/papers/w33536) |
| Subscription, charged once if any activity uses AI | $20 a month | $0 to $60 | Published US price of ChatGPT Plus; free and $8 plans exist (https://www.openai.com/blog/introducing-chatgpt-go) |
| Connection raises the level health drifts toward | 0.184 | 0 to 0.293 | Odds ratio for survival 1.50, or 1.91 for broad measures of social integration (Holt-Lunstad 2010, https://pmc.ncbi.nlm.nih.gov/articles/PMC2910600) |

The time saving stays at 5.4% of work hours for adopters, as in v2 (Bick, Blandin and Deming, St. Louis Fed).

**These sources are weaker than the numbers look.**
- The Danish and US time-use studies are working papers. The Danish shares count people choosing an answer, not hours, so 10% is a reading of the survey, not a measurement.
- The connection value treats a link between relationships and survival as if it caused better health. The odds ratio of 1.50 is converted to 0.22 standard deviations and matched to the ten-year health gap between better and less connected people. Zero is therefore in the range.

## Do the ranges change the answer?
| Case | Adaptive gain | Range across populations |
|---|---|---|
| No saved work time kept | -0.27 | -0.30 to -0.22 |
| Half kept | +0.04 | -0.01 to +0.08 |
| Free AI | -0.11 | -0.13 to -0.07 |
| $60 a month | -0.36 | -0.40 to -0.31 |
| Work time saving of 10%, not 5.4% | -0.14 | -0.19 to -0.10 |
| Adaptive rule counts only the time a person keeps | -0.07 | -0.10 to -0.04 |
| All three settings most favorable to AI | +0.20 | +0.15 to +0.23 |
| All three least favorable | -0.42 | -0.47 to -0.37 |

So the sign depends mainly on how much saved work time people keep. Ranges cover different fictional populations only, not every uncertainty.

## Read before using
- **This does not show that AI is bad for people.** The model gives no credit for better work, higher pay or more enjoyable tasks.
- A person can always choose Human-led. Adaptive loses because its monthly rule is not the score it is judged on.
- Original assumptions still in place: priority weights, access, privacy costs, setup and checking time, savings outside work, and the size of the freedom effects.
- **Weeks 1, 2, 20, 45, 49 and 50 still conflict with published evidence** that these corrections do not address. Network weeks 17, 18 and 22 depend on an assumed network.
- Only weeks 7, 10, 13, 14, 25, 26, 29, 32, 45, 50, 51 and 52 use the corrected mechanisms. The other 40 change only because the people do.
- **One measure was corrected during this work.** Weeks 13, 26, 45 and 51 now count only tasks taking at least 15 minutes a day. Many US adults have no paid work or little care time, and the first test run counted tasks nobody does. Published numbers are unaffected, since every task in the original 1,000 passes. The 25% and reversal rules were written before any corrected results and did not change.
- US populations use their own calibrated decisions, offers and income events, so weeks built on those tables can shift slightly.

## Files
- `corrections.py`, `params.json`: the three corrections and their frozen settings
- `run.py`, `headlines.py`: the rerun, one headline per experiment, and the rules for holds, size changes and reversed
- `experiments.csv`: the 52 headlines; `cohort_values.csv`: every population
- `core_model.csv`: each step and range; `dimensions.csv`: Adaptive gain by life dimension
- `test.py`: seven checks

## Rebuild
From the repository root, with Python 3.12 or later and `requirements.txt` installed:

    python publication_verify.py
    python science-us-v2/corrections.py    # optional, about 5 minutes: recalibrates params.json
    python science-us-v2/run.py            # about 15 minutes on two cores
    python science-us-v2/test.py
