# Multi-country population, first version

10,000 fictional adults, 2,000 each for the Philippines, Indonesia, the United States, Kenya and Brazil, built from published statistics. **Every person is invented. Do not use this to rank countries or describe real people.** Prepared by Claude. Independent review: pending.

## Is the equation universal? Not shown
The [test plan](TEST-PLAN.md) was committed before any wellbeing averages were entered. It asks whether income and life expectancy predict a country's average better than simply using the average of the others, across 22 countries and territories.

| Dimension | Error cut by best model | Countries where it wins | Result (needs 20% and 60%) |
|---|---|---|---|
| Health | 31% | 68% | **Pass** |
| Money (not worrying about expenses) | 17% | 68% | Fail |
| Connection | 16% | 68% | Fail |
| Meaning | 15% | 73% | Fail |
| Contribution (volunteering) | -2% | 64% | Fail |

Shuffling the health averages at random passed in 2 of 400 tries, so the pass is unlikely to be luck. The direction matters: people in richer countries rate their health **lower**. That may reflect age or how people use rating scales, not worse health.

**Held-back country.** Brazil was predicted from the other four. Meaning was close (7.98 predicted, 7.83 published). Health was fair (7.60 against 7.16). Money (5.68 against 4.02), connection (8.08 against 7.46) and volunteering (35% against 19%) missed by more than countries typically differ from the average.

**What follows:** each country needs its own measured inputs. Four countries cannot stand in for a fifth.

## What is measured and what is assumed
| Part | Source |
|---|---|
| Age and sex | UN World Population Prospects 2024, for 2023 |
| Employment | World Bank, modeled ILO estimates, 2023 |
| Weekly hours | ILO 2026 figures as republished by World Population Review. Confirm at ILOSTAT |
| Income and inequality | World Bank survey average per person a day (2021 PPP) and Gini. Some countries measure income and others spending |
| Online | World Bank, 2024 or 2025 |
| Health, money, meaning, connection, volunteering | Global Flourishing Study wave 1 country averages, from published papers. Build countries only |
| Links between the five | One pattern pooled across 22 countries (Zambelli and others 2025) |
| Age patterns for health, money and connection | Averages across 22 countries, not each country's own |

**Assumed, with no source for these countries:** the spread of meaning and connection (except connection in Indonesia), employment by age, spread of working hours, and how income links to being online and to money worries.

**Left blank, not invented:** freedom and growth. The study asks about freedom, but its country averages could not be reached. For growth, only a country ranking was found.

**Brazil's wellbeing columns are predictions, not measurements,** so that it stays a fair test for later versions.

## Independent check: poverty rates, not used in the build
| Share of people below | Philippines | Indonesia | United States | Kenya | Brazil |
|---|---|---|---|---|---|
| $3.00 a day, built / published | 9.5 / 5.3 | 8.1 / 3.7 | 0.0 / 1.1 | 43.9 / 45.5 | 4.3 / 3.0 |
| $8.30 a day, built / published | 55.6 / 58.7 | 59.5 / 64.1 | 0.2 / 1.8 | 88.5 / 90.1 | 23.4 / 20.6 |

The broad shape is right. Extreme poverty is overstated in the Philippines and Indonesia, about double, and the poorest Americans are missing.

## Limits
- **Published averages, not survey records.** The study's records are open through the Center for Open Science but could not be reached from here. They would replace most assumptions above.
- Averages were read from published tables through a text extract. Check them against the papers before publication.
- The study's authors warn that answers depend on language and culture, and often make sense only within a country.
- The 22 places include no low-income Asian or Latin American country. This is not the world.
- **Not connected to the 52 models or the AI scenarios.** Those stay US-only until time use, AI prices and AI time savings exist for each country.

## Sources
- Country health: https://pmc.ncbi.nlm.nih.gov/articles/PMC12042321/
- Financial security: https://pmc.ncbi.nlm.nih.gov/articles/PMC12106069/
- Meaning and connection: https://pmc.ncbi.nlm.nih.gov/articles/PMC13499843/
- Connection by age and spread: https://link.springer.com/article/10.1007/s11205-025-03743-2
- Volunteering: https://pmc.ncbi.nlm.nih.gov/articles/PMC12256606
- Links: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12361562/
- Population and life expectancy: https://github.com/PPgp/wpp2024
- World Bank API indicators: NY.GDP.PCAP.PP.KD, SI.SPR.PCAP, SI.POV.GINI, SL.EMP.TOTL.SP.MA.ZS, SL.EMP.TOTL.SP.FE.ZS, IT.NET.USER.ZS, SI.POV.DDAY, SI.POV.UMIC
- Hours: https://worldpopulationreview.com/country-rankings/hardest-working-countries

## Rebuild
    python science-global-v1/test_universal.py
    python science-global-v1/build.py
    python science-global-v1/test_build.py
