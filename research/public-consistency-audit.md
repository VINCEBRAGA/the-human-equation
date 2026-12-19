# Public experiment consistency audit — v1.4 working review

Scope: structural and editorial cross-check of the 52-row experiment register, 52-row editorial review, and 175 metric records. Not an independent scientific review or a recomputation of the experiments.

## Subsequent corrections

The table below records the historical v1.4 review. See the [current register](experiment_register.csv) for revised titles, limits and actions.

- 023 now uses the same 14 named traits and population standard deviations as the chart. Median distance is 0.956695.
- 034 excludes one self-match. Of 999 ordered matches, 348 favor the first person on both tasks and 363 favor the second. The 288 remaining matches include ties. The ratio test is a separate comparison.
- 047 selects money by name. The mean difference is 0.015906 on the utility scale, or 1.5906 points out of 100. The histogram already used money.
- 051 shows 765 profiles using one mode, 193 using two and 42 using three. The earlier chart showed retrospective utility rankings across different scenarios.

Run `python publication_verify.py` and `python research/verify_build.py` to check the published inputs and these comparisons. The source populations, trajectory parameters and publication approvals are unchanged.

## Cross-check results

```json
{
  "registerRows": 52,
  "editorialRows": 52,
  "metricRows": 175,
  "uniqueRegister": 52,
  "uniqueEditorial": 52,
  "missingEditorial": [],
  "missingMetric": [],
  "nonfinite": 0,
  "missingSource": 0,
  "missingLimit": 0,
  "metricCountMismatch": [],
  "titleMismatch": [],
  "methodMismatch": [],
  "limitMismatch": [],
  "actionMismatch": [],
  "approved": []
}
```

## Publication status

33 robustness or reframing required; 12 revised mechanisms awaiting review; 7 scoped educational candidates; 0 publication-approved. Candidate experiments: 7, 13, 23, 25, 38, 41, 43. All require human editorial approval. Suggested three-post pilot: 13 (setup costs), 25 (AI and capabilities), 43 (simple rules); distinct themes, conditional framing, no personal advice. Final wording and figures must be checked against sources before posting.

## Individual review queue

| Experiment | Status | Next scientific or editorial action |
|---|---|---|
| 1. Same circumstances, different priorities | Robustness or reframing required | Use weighted utility in the headline. The outcome vector stays fixed while weights vary. |
| 2. How wide is the range of possible futures? | Robustness or reframing required | Describe the shock distribution and use a range rather than a personal financial forecast. |
| 3. Does health change the value of money? | Revised mechanism awaiting review | Show two utility curves side by side. Label both assumed rather than fitted. |
| 4. Which priority explains the most variation? | Robustness or reframing required | State that independent uniform inputs suppress correlations. Repeat with correlated draws. |
| 5. Should you start with your weakest score? | Robustness or reframing required | Compare equal feasible gains and realistic costs before ranking opportunities. |
| 6. How many goals can one budget support? | Robustness or reframing required | Show the switch from two goals to one as overhead rises. |
| 7. Can several choices be defensible? | Scoped educational candidate | Explain nondominance with two options and one trade-off. Four dimensions omit three others. |
| 8. Where does an extra hour help most? | Robustness or reframing required | Rename the post around a fixed budget. Show how equal costs favor the targeted rule. |
| 9. How different are two 24-hour days? | Robustness or reframing required | Show a distribution of available hours. Avoid treating care as discretionary. |
| 10. Where does saved time go? | Robustness or reframing required | Compare alternative allocations of saved time instead of implying observed behavior. |
| 11. When should we measure practice? | Revised mechanism awaiting review | Replace the life-changing hook. Show equal 140-minute doses at two assessment dates. |
| 12. Can batching make faster work feel slower? | Robustness or reframing required | Keep batch size separate from processing speed. Include an unaccelerated baseline. |
| 13. How many uses repay setup time? | Scoped educational candidate | Lead with setup amortization. Show 53.2% versus 15.2% and exclude profits. |
| 14. What disappears during an outage? | Robustness or reframing required | Distinguish loss of saved hours from total inability to work. |
| 15. What counts as a productive day? | Robustness or reframing required | Change most productive to best under which objective. Vary the fatigue curve. |
| 16. How much do starting resources explain? | Robustness or reframing required | Report association across generated resource groups. Avoid real-world inequality claims. |
| 17. Who connects different parts of a network? | Robustness or reframing required | Change influence to network position. Compare betweenness with simulated removal. |
| 18. How far can one opportunity travel? | Robustness or reframing required | Show trial spread and graph dependence. Keep luck as a metaphor only. |
| 19. Can more contact coexist with loneliness? | Revised mechanism awaiting review | Use a contact-quality proxy label. Avoid claims about measured loneliness. |
| 20. What makes two profiles compatible? | Revised mechanism awaiting review | Contrast two definitions of similarity. Suppress compatibility advice. |
| 21. When do two improvements overlap? | Robustness or reframing required | Use the four factorial cells and report the interaction on one named scale. |
| 22. How fragile is this network? | Robustness or reframing required | Use one network and give the removal rule. Test a second graph family. |
| 23. How far are you from the average profile? | Scoped educational candidate | Illustrate the 14-feature distance. Show a second weighting before generalizing. |
| 24. Can confidence exceed accuracy? | Robustness or reframing required | Separate calibration error and accuracy. Show bin counts. |
| 25. What does the average capability score hide? | Scoped educational candidate | Compare assisted and independent scores explicitly. Flag shared network dependence. |
| 26. Can a faster task require more effort? | Revised mechanism awaiting review | Separate effort and elapsed minutes. Show a verification threshold. |
| 27. When does experience help a transition? | Revised mechanism awaiting review | Give transition probabilities before interpreting recovery time. |
| 28. What if priorities shift with age? | Robustness or reframing required | Call the age pattern a preference scenario. No observed aging cohort exists. |
| 29. How much fallback capacity do we need? | Revised mechanism awaiting review | Describe independent fallback and degraded service separately. |
| 30. Is the weakest skill always the best investment? | Revised mechanism awaiting review | Compare minimum and average skill objectives with an explicit tie rule. |
| 31. When does slower learning pay off? | Robustness or reframing required | Show the time at which the curves cross under stated decay rates. |
| 32. How much does assistance add today? | Robustness or reframing required | Remove weaker without. Compare assisted and unassisted levels at one time. |
| 33. What happens to prices when supply grows? | Robustness or reframing required | Use an assumed price curve. The result follows from inverse pricing. |
| 34. When does relative advantage matter? | Robustness or reframing required | Include a two-person opportunity-cost example. Avoid claims of measured specialization. |
| 35. How sensitive is a job match to its cutoff? | Revised mechanism awaiting review | Show sensitivity to the occupation cutoff. Remove career-fit language. |
| 36. What protects against a bad demand draw? | Robustness or reframing required | Add correlated demand to the downside comparison. |
| 37. What can a wrong decision cost? | Robustness or reframing required | Label loss units fictional. Avoid inference about decision speed. |
| 38. What makes a probability forecast useful? | Scoped educational candidate | Separate Brier score from calibration. Label the held-out prevalence benchmark. |
| 39. How far should new evidence move a belief? | Robustness or reframing required | Give one prior and likelihood ratio. Explain how the likelihood was chosen. |
| 40. Does more exploration always help? | Robustness or reframing required | Report variation across seeds before treating similar means as equivalent. |
| 41. When should you stop looking? | Scoped educational candidate | Lead with the held-out 40.3% versus 9.3%. Label training separately. |
| 42. What is the option to say no worth? | Robustness or reframing required | Compare refusal with forced acceptance. Waiting has no identified value here. |
| 43. How close did a simple rule get? | Scoped educational candidate | Replace beats with nearly matches. Show 62.08% versus 62.10% with the same test set. |
| 44. When is searching worth the cost? | Robustness or reframing required | Plot search cost against offer count. Do not imply choice overload. |
| 45. What price would you put on privacy? | Revised mechanism awaiting review | Distinguish modeled privacy cost from actual harm or risk. |
| 46. Can achievement and satisfaction diverge? | Revised mechanism awaiting review | Separate generated satisfaction from reported experience. |
| 47. When does a money target miss the goal? | Robustness or reframing required | Define the proxy and target before describing any loss. |
| 48. Can a transfer raise total modeled value? | Robustness or reframing required | Show giver and receiver changes separately. Vary transfer costs. |
| 49. Whose priorities drive the recommendation? | Robustness or reframing required | Explain preference aggregation. Avoid attributing values to AI itself. |
| 50. How much time does a privacy limit cost? | Robustness or reframing required | Show which alternatives the ceiling removes and their time cost. |
| 51. Does one AI mode fit every task? | Robustness or reframing required | Replace perfect with fastest under these assumptions. Add a fee-aware comparison. |
| 52. Can a majority benefit while the average falls? | Revised mechanism awaiting review | Show the mean and fraction ahead at 4x fees. Separate matched runs from unique people. |

## Release safeguards

Keep all experiments discoverable as educational simulations. Feature candidates with explicit assumptions; do not present other items as approved findings. Preserve original model results, historical metrics and intellectual-property notices. Re-run scientific tests if calculations change. Independent external validity remains unestablished.
