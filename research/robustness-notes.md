# Additional robustness checks

Run `python research/robustness.py` from the repository root. The 49 results are in robustness.csv. These are supplementary, not replacements for the historical metrics.

- 006: median optimal goal count changes from two to one as overhead rises; one-goal share ranges from 24.6% to 100%. Conditional on equal allocation and concave gain.
- 012: mean delay increases with batch size at each of three downstream service means across 20 matched seeds. No unaccelerated comparator; no claim about automation itself.
- 023: leave-one-feature-out median distance ranges 0.948–0.969 and Spearman correlation 0.965–0.983. Equal standardized weights; no alternative generator or weighting test.

All results concern synthetic people or simulated queues. No independent scientific approval is implied.
