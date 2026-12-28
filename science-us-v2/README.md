# US population, corrected models (v2)

All 52 experiments rerun on 20 US-calibrated populations of 1,000 fictional adults, in three steps: the original model, three corrections to the core model, then priority weights based on published surveys. Baseline commit: `e35a2bc`. Nothing in the existing folders, dashboard or published drafts is changed.

**These are model outputs, not findings about real people. Prepared by Claude, which also wrote earlier versions. Independent review: pending.**

## Result
In the final model, no AI strategy beats Human-led on average. Adaptive falls from +0.26 to **-0.23 points out of 100** (range across populations -0.27 to -0.20) and is ahead for 17% of people.

| Core model, mean over 20 populations | Adaptive gain | Ahead |
|---|---|---|
| Original model, US people | +1.55 | 75% |
| v2 + privacy (starting point) | +0.26 | 70% |
| + saved work time | -0.23 | 22% |
| + flat fee | -0.20 | 20% |
| + connection to health | -0.20 | 22% |
| + published priorities (**final model**) | **-0.23** | **17%** |

The saved-time correction decides the sign. The connection link barely matters, because AI hardly changes connection in this model. Published priorities barely move the average, but they do change what is recommended (weeks 6, 15 and 49).

| Headline of the 52 experiments, against the original 1,000 | Count |
|---|---|
| Holds within 25% | 28 |
| Size changes by more than 25% | 18 |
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

## Priority weights
The original weights were equal on average and had no source. They now come from two US trade-off studies:

- **Averages:** Benjamin, Heffetz, Kimball and Szembrot 2014, Table 2 (https://pmc.ncbi.nlm.nih.gov/articles/PMC4231438). 4,608 people chose between options that made some parts of life better and others worse. A coefficient measures the pull of moving one part of life from worst to best, which is also what a weight means here.
- **Spread between people:** Benjamin and others 2025, NBER 33846 (https://www.nber.org/papers/w33846), a working paper.

| Dimension | Before | Now | Survey questions matched |
|---|---|---|---|
| Wellbeing | 14.3% | 21.2% | Health |
| Money | 14.3% | 17.1% | Financial security |
| Freedom | 14.3% | 14.8% | Options and choice; control; independence |
| Meaning | 14.3% | 14.3% | Purpose; a meaningful life; doing worthwhile things |
| Connection | 14.3% | 12.1% | People to turn to; belonging; family relationships; not being lonely |
| Growth | 14.3% | 10.7% | Knowledge and skills; personal growth; competence |
| Contribution | 14.3% | 9.8% | Making a difference; a role in society |

**Limits**
- **Matching questions to dimensions is our judgment.** Another match (`broad` in `priority_sources.csv`) moves money to 13.1% and wellbeing to 17.2%. The AI result stays negative, at -0.20.
- Who gets which priorities is still random. The studies find far more variation within demographic groups than between them, and publish no usable links between one person's priorities.
- Neither sample represents all US adults, and the 2025 figures for spread cover general wellbeing questions. Family, health and money vary more.
- The coefficients were read from the published table through a text extract. A reviewer should confirm them against the paper.
- Better weights do not show that U measures life satisfaction. Research finds personal weights add no accuracy (Rohrer and Schmukle 2018). That needs our own survey: see [the roadmap](../PRODUCT-ROADMAP.md).

## Do the ranges change the answer?
| Case | Adaptive gain | Range across populations |
|---|---|---|
| No saved work time kept | -0.28 | -0.32 to -0.24 |
| Half kept | -0.05 | -0.08 to -0.00 |
| Free AI | -0.12 | -0.14 to -0.10 |
| $60 a month | -0.41 | -0.45 to -0.35 |
| Work time saving of 10%, not 5.4% | -0.22 | -0.28 to -0.18 |
| Adaptive rule counts only the time a person keeps | -0.10 | -0.13 to -0.07 |
| Everyone shares the published average priorities | -0.28 | -0.30 to -0.25 |
| Smallest and largest published spread | -0.25 and -0.21 | -0.28 to -0.18 |
| All three settings most favorable to AI | +0.12 | +0.08 to +0.15 |
| All three least favorable | -0.45 | -0.50 to -0.39 |

So the sign depends mainly on how much saved work time people keep. Ranges cover different fictional populations only, not every uncertainty.

## Read before using
- **This does not show that AI is bad for people.** The model gives no credit for better work, higher pay or more enjoyable tasks.
- A person can always choose Human-led. Adaptive loses because its monthly rule is not the score it is judged on.
- Original assumptions still in place: access, privacy costs, setup and checking time, savings outside work, and the size of the freedom effects.
- **Weeks 1, 2, 20, 45, 49 and 50 still conflict with published evidence** that these corrections do not address. Network weeks 17, 18 and 22 depend on an assumed network.
- Only weeks 7, 10, 13, 14, 25, 26, 29, 32, 45, 50, 51 and 52 use the corrected mechanisms. The other 40 change only because the people or their priorities do.
- **One measure was corrected during this work.** Weeks 13, 26, 45 and 51 now count only tasks taking at least 15 minutes a day. Many US adults have no paid work or little care time, and the first test run counted tasks nobody does. Published numbers are unaffected, since every task in the original 1,000 passes. The 25% and reversal rules were written before any corrected results and did not change.
- US populations use their own calibrated decisions, offers and income events, so weeks built on those tables can shift slightly.

## Files
- `corrections.py`, `params.json`: the three corrections and their frozen settings
- `priorities.py`, `priority_sources.csv`: the published weights and the survey questions behind them
- `run.py`, `headlines.py`: the rerun, one headline per experiment, and the rules for holds, size changes and reversed
- `experiments.csv`: the 52 headlines; `cohort_values.csv`: every population
- `core_model.csv`: each step and range; `dimensions.csv`: Adaptive gain by life dimension
- `test.py`: eleven checks

## Rebuild
From the repository root, with Python 3.12 or later and `requirements.txt` installed:

    python publication_verify.py
    python science-us-v2/corrections.py    # optional, about 5 minutes: recalibrates params.json
    python science-us-v2/run.py            # about 25 minutes on two cores
    python science-us-v2/test.py
