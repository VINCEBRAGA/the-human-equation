# Can we measure the proposed study outcomes?

**HE V3.1 • 27 December 2026 • Synthetic rehearsal only**

This calculation uses deliberately invented examples to catch errors in denominators, scoring, ties and follow-up. No one enrolled. The results say nothing about real profiles, the quality of any prediction or the number of volunteers to recruit.

## Run locally

From this directory, using Python 3.12 and its standard library, run

```sh
python3 -B -m unittest -v
python3 -B rehearse.py
```

The second command prints only aggregate JSON. It accepts no arguments and reads only the pinned benchmark. It never accesses the browser, contacts a server or writes a dataset. The walkthrough illustrates the second fixed example, CBCCCAA. The program never reads the walkthrough. Keep human data out of this folder.

[benchmark.csv](benchmark.csv) is an exact copy of the [V3.0 predictions](https://github.com/VINCEBRAGA/the-human-equation/blob/4f48febd8846040eec725c508912986576b1eda7/research/scientific-validation-v3/benchmark.csv). SHA-256 `b0ed353af9e5b6d77b3014a7f006a868722d30be3f90b86c3e1c723a1950866a`. See the [V3.0 proposal](https://github.com/VINCEBRAGA/the-human-equation/blob/4f48febd8846040eec725c508912986576b1eda7/research/scientific-validation-v3/Study.md) for the assumptions. A changed quiz, option order or forecast requires a new instrument check. The script uses counts divided by their denominators to avoid rounding the three option probabilities.

## Worked example

The 20 invented paths cover edge cases. Two examples include prior exposure and two more skip an item. All three forecast rules use the same 16 complete first-time examples. Four of those have tied leads before manual selection. They count toward the choice comparison but stay outside the single-reading test.

**Would the matched reading be preferred?** Among the 12 unique leads, ten give a verdict. Four prefer the matched text, two prefer the alternative, two choose both and two choose neither. Two skip. The match position alternates in these fixtures. In a future study it would be randomized.

The score is +1 for a match, −1 for the alternative and zero for both or neither. The mean is +0.20 among ten answers. Assigning both skips to the alternative or both to the match bounds the mean among all 12 at 0.000 to +0.333. This bound does not cover people who failed to finish the quiz. The illustrative bootstrap range for the ten answers is −0.30 to +0.60.

**How would choices compare with simulations?** For each item, sum the three squared differences between predicted probabilities and the selected option's one-hot values. Average across seven items per case. This multiclass Brier score ranges from 0 to 2, lower being better. Subtract the equal-choice score within each case before averaging. The tie check compares a separate structural prediction with 4/16 tied paths.

| Frozen rule | Mean Brier | Paired difference vs equal | Illustrative 95% range for difference | Predicted ties |
|---|---:|---:|---:|---:|
| Equal | 0.666667 | 0 | 0 to 0 | 54.87% |
| Highest offered weight | 0.693684 | +0.027017 | −0.005393 to +0.059053 | 0% |
| Proportional to weights | 0.667964 | +0.001298 | −0.015676 to +0.018664 | 46.58% |

**How would repeat stability be checked?** Eight fictional offers at day ten yield six complete repeats, one partial and one missing. Exact item agreement is 29/42 (69.0%). The average overlap of the leading sets, intersection divided by union, is 60.7%. Across all 30 possible mismatched pairings the corresponding averages are 36.7% and 17.4%. Only four pairs have unique leads twice and three of those agree. Manual tie decisions do not break ties in this analysis.

## Limits and tests

Each bootstrap illustration resamples entire cases or linked pairs, 2,000 times with seed 310. The reported endpoints are the 50th and 1,950th ordered replicate means. The handpicked fixture and small denominators make these demonstrations unsuitable for inference or model selection. Re-pairing is descriptive. The script does not test blend validity, changes in circumstances, outcome prediction, real missingness or population representativeness.

Eleven tests passed on Python 3.12.16, including enumeration of all 2,187 paths, rejection of malformed choices and a mismatched forecast pin, Brier endpoints, side coding, skips, follow-up denominators and deterministic replay. Independent statistical review and a prospectively frozen protocol are still required before any real study.
