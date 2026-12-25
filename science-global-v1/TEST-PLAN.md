# Test plan, written before the wellbeing data were collected

**Date:** 25 December 2026. **Author:** Claude, for the founder. Committed before any country averages for wellbeing were entered in this folder.
This is a plan recorded in our own repository. It is not a public registration.

## Countries
- **Build:** Philippines, Indonesia, United States, Kenya.
- **Held back:** Brazil. Chosen because it is on a continent none of the build countries is on, it has a middle income, and it is in the Global Flourishing Study. No wellbeing result for Brazil was used in the choice.

## Question
Can country facts (income, age, health, jobs, schooling) predict a country's average wellbeing better than simply using the average of other countries?

## Two tests
1. **Held-back country.** Fit on the four build countries, predict Brazil. With four countries this is weak evidence either way.
2. **Leave one out.** Repeat across every Global Flourishing Study country with complete published data, leaving out one at a time.

## Models, simplest first
- **A. Baseline:** the average of the other countries.
- **B. Income only:** a straight line on log income per person.
- **C. Income and life expectancy:** the same, with shrinkage chosen inside the training countries only.

## Pass mark
A dimension is **predictable across countries** only if B or C has a mean absolute error at least 20% below A in the leave-one-out test, and beats A in at least 60% of countries. Otherwise the database uses the country's own measured average, and the dimension is reported as **not shown to be universal**. A country with no measured average gets the average of other countries with the full between-country range.

All results are reported, whether they pass or fail. Predicting an average is not the same as predicting a person.
