# World Values Survey test plan, written before computing results

**Date:** 25 December 2026. **Author:** Claude, for the founder. Before writing this, only the column names, country list, years, sample sizes, answer ranges and share of missing answers were looked at. This is a plan in our own repository, not a public registration.

**Data:** World Values Survey wave 7 (2017-2022), version 6.0. 97,220 people, 66 countries and territories. Questions: health (Q47, reversed so higher is better), freedom of choice and control (Q48), life satisfaction (Q49), household finances (Q50). Survey weights are used. Each question is put on a 0 to 10 scale.

## Test 1. Do two independent surveys agree?
Compare with the Global Flourishing Study.
- **Country averages for health:** pass if the rank correlation across shared countries is at least 0.5.
- **Links between people** (life satisfaction with health, life satisfaction with finances, health with finances): pass if the typical country's link has the same sign and is within 0.15 of the Flourishing Study's pooled link. The finance questions differ (satisfaction here, worry there), so a miss on those is weaker evidence.

## Test 2. Can country facts predict country averages?
Same models and same pass mark as the main [test plan](../TEST-PLAN.md): at least 20% less error than the average of other countries, and better in at least 60% of countries. Applied to health, freedom, life satisfaction and finances, for every country with income and life expectancy data. The health result repeats the earlier test on a different survey.

## Test 3. Does one equation work across countries?
Predict each person's life satisfaction from health, freedom and finances.
- **Own weights:** learned inside the country, checked on people left out (5 folds).
- **Shared weights:** learned only from the other countries.
- **Equal weights:** the three questions, standardized inside the country, simply averaged.

A country's own average and spread are allowed in all three, so this tests the weights, not the levels.
- **Shared weights pass** if they keep at least 90% of the own-weights accuracy (squared correlation) in at least 80% of countries.
- **Equal weights pass** by the same rule.

All results are reported, pass or fail. These are links at one point in time, not causes.
