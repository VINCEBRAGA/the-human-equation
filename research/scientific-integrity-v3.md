# How to read the corrected simulations

This educational beta explores choices made by fictional people. A simulated score cannot show that a strategy improves real lives. The 52 research records retain their original review status. Independent scientific approval is pending.

## What changed

| Check | Result |
|---|---|
| Observation source | The [download](../beta/data/observations.json) and the [reviewed dashboard data](../dashboard/observations.json) contain the same 205,375 bytes. The importer checks the file size and SHA-256. |
| Experiment 37 | Withdrawn as a research finding. We chose the distribution of losses. The simulated average of 33.88 units illustrates that choice. Both public views keep the teaching example. |
| Work time | In the original 1,000, v2 gives 5.401% potential time saved after setup and checking. Outages bring the realized value to 5.184%. Both average over work choices with AI and positive work hours across three fixed policies. The [separate sensitivity run](../science-integrated-v2/time_savings.csv) targets realized savings and moves the Adaptive gap from −0.0684 to −0.0609 points. |
| Subscription | The [two US scenarios](../science-evidence/data/scenario.csv) now bill $20 once in each month with any AI choice. A person with no AI choice pays zero. With all saved time retained, Adaptive changes from +0.3946 to +0.2998 points and AI-Enabled from +0.1248 to −0.0229. With all saved work time returned to work, Adaptive changes from −0.1924 to −0.2817. |
| Best plan | V3 reports the selected plan and the highest candidate separately for all eight cases. For v2 with privacy on the original 1,000, the selected plans averaged +0.147555 points during planning. The candidate maximum averaged +0.151533. Testing on other seeds gave +0.144008. [See the tie rule and assumptions](../science-integrated-v3/README.md). |
| Money | For positive monthly income, the money score is `min(1, ln(1 + max(cash, 0) / income) / 3)`. In v1 at reference settings, 1,278 of 3,000 Human-led outcomes reached the ceiling. Of those, 282 fell below it under Adaptive. A ceiling in one strategy gives no guarantee about another. |

The subscription exercise isolates billing. The choice and cash tests retain a $5 share per activity, and an outage after the choice still incurs the fee. This does not model a joint purchase decision or cancellation. These US cases use one seed and 10,000 simulated adults. The reference fee schedules and original charts are unchanged.

## Why the majority and average can disagree

At four times the reference fee in v2, Adaptive beat Human-led in 1,535 of 3,000 paired year-ten comparisons. The average win was 0.116 points and the average loss was 0.789. The overall mean was −0.326 points on a 100-point scale. The same 1,000 people appear in three runs. Counting any positive difference gives 51.2% ahead. Counting only differences above 0.01 points gives 43.6%. This threshold illustrates sensitivity. Its importance to real people is unknown. The Experiment 52 chart shows v1 at standard fees.

## Reproduction

From the repository root, use the [project dependencies](../requirements.txt). The last two simulations are the longest. Compare their policy shares and test outcomes with the archived tables.

```sh
python publication_verify.py
python science-integrated-v2/time_savings.py
python science-evidence/scenarios.py
python science-evidence/build.py --check
python scripts/test_science_integrity.py
python dashboard/test_assumptions_browser.py
python science-integrated-v3/run.py original
python science-integrated-v3/run.py us
```

The browser test requires the Playwright browsers. The v3 planner uses fork-based multiprocessing. The [baseline](https://github.com/VINCEBRAGA/the-human-equation/tree/4dedbf878540485a518cbc83c8ad28e9377a1c26) preserves the earlier reports for comparison.
