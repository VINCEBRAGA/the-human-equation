# World Values Survey results

Three tests on answers from 97,220 people in 66 countries and territories (wave 7, 2017-2022). The [test plan](TEST-PLAN.md) was committed before any result was computed. Prepared by Claude. Independent review: pending.

**Use limits.** The survey is free for non-profit use, must be cited, and its files must not be redistributed. Only country summaries are stored here. **Do not use this folder in a commercial product without the survey association's permission.** Everything from this survey is kept in this one folder so it can be removed.

**This folder's data is not covered by the repository's CC BY 4.0 dataset license**, which allows commercial reuse. The CSV files here are for non-profit use only, under the survey's own terms. The founder confirmed on 25 December 2026 that The Human Equation is non-profit. Do not copy these files into the separate commercial repository.

## Results
| Test | Result |
|---|---|
| One set of weights works across countries | **Pass.** Weights learned in other countries keep at least 90% of the accuracy of a country's own weights in 95% of countries (needs 80%) |
| Equal weights work as well | **Fail.** They reach 90% in 67% of countries |
| Income and life expectancy predict country averages | **Fail for all four questions**: health, freedom, life satisfaction and finances |
| Two surveys agree on links between people | Two of three pass: life satisfaction with health (0.30 here, 0.40 there) and health with finances (0.27, 0.24). Life satisfaction with finances does not (0.54, 0.33), but the finance questions differ |
| Two surveys agree on which countries report better health | **Fail.** Rank correlation 0.41 across 16 shared countries (needs 0.5) |

**What this means:** how health, freedom and finances combine into life satisfaction looks similar across countries. The starting levels do not transfer. So the shape can be shared, and each country needs its own measured levels.

**Correction to the earlier finding.** The first test, on the Flourishing Study, found health predictable from income and life expectancy. It does not hold here (0% less error, 63 countries). Treat health as **not** shown to be predictable.

## How strong is the pass?
- The three questions explain a typical 38% of the differences in life satisfaction between people, and only 21% in the Philippines, 24% in Kenya and 25% in Brazil. Most of what makes a life satisfying is not captured.
- The test is not very demanding: even equal weights keep about 90% in a typical country.
- Freedom, life satisfaction and finances are asked one after another on similar scales, which can inflate their links.
- These are links at one moment, not causes. Ages, dates and survey methods differ by country.

## Checks added after seeing the results (exploratory)
- **Iraq looks unreliable.** 88% of respondents gave the same answer to life satisfaction and finances, against 32% in a typical country. Without Iraq, shared weights pass in 97% of countries.
- **Shared weights:** finances 50%, freedom 34%, health 16%.
- **The model's current priority weights** give health the most. Applied here, they keep 90% in 48% of countries. They come from what people say they would choose, which is a different question from what goes with being satisfied.

## Freedom scores
`freedom.csv` adds a 0 to 10 freedom score to the 10,000 fictional people, matching each country's average, spread and links with health and finances. Links with meaning, connection and volunteering are unknown and left out. Brazil uses the average of the other four countries, so it stays a fair test. **It has not been merged into `people.csv`.**

## Rebuild
Download "WVS Cross-National Wave 7 csv v6.0" from https://www.worldvaluessurvey.org and keep it outside this repository.

    python science-global-v1/wvs/analyze.py /path/to/WVS_Cross-National_Wave_7_csv_v6_0.csv
    python science-global-v1/wvs/extra.py /path/to/WVS_Cross-National_Wave_7_csv_v6_0.csv
    python science-global-v1/wvs/freedom.py
    python science-global-v1/wvs/test_wvs.py

## Citation
Haerpfer, C., Inglehart, R., Moreno, A., Welzel, C., Kizilova, K., Diez-Medrano, J., Lagos, M., Norris, P., Ponarin, E. and Puranen, B. (eds.) (2022). World Values Survey: Round Seven - Country-Pooled Datafile Version 6.0. Madrid, Spain and Vienna, Austria: JD Systems Institute and WVSA Secretariat. doi:10.14281/18241.24. Confirm this wording against the survey's own citation page before publishing.

GDP per person: World Bank NY.GDP.PCAP.PP.KD, 2019. Life expectancy: UN World Population Prospects 2024, for 2019.
