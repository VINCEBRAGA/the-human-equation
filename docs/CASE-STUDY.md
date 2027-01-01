# Case study: building Lifny

**AI orchestration by Vincent Braga** · **Built:** December 2026 · **Status:** public beta at [lifny.com](https://www.lifny.com)

## The problem

As AI saves people time, what should that time be for? The project began as a research framework and a simulation of 1,000 fictional adults. It had a lot of data, but no quick way for a visitor to connect it to their own week.

## What was built

- **A quiz:** seven everyday choices, up to three tie-breakers, 28 illustrated profiles and one small change to try
- **A simulation lab:** 52 Python experiments and an interactive dashboard
- **A safety net:** automated checks for the quiz, the dashboard and the research files on every push

## Four key decisions

| Decision | Trade-off |
|---|---|
| **Lead with the quiz.** The home page opens on the quiz, and the science moved from the main menu to the footer | The research is less visible, but a first-time visitor has one clear thing to do |
| **No accounts, and analytics off by default.** Quiz answers are kept out of analytics | Usage data covers only visitors who opt in |
| **No framework.** The site is plain HTML, CSS and JavaScript | It has no build step, but shared structure has to be maintained by hand |
| **Load on demand.** Pictures load as they come into view, and research data loads when The Science is opened | The loading code is more complex, but phones no longer fetch all 28 cards at the start |

## What went wrong: the headline result disappeared

The first model compared living without AI to an "Adaptive" strategy that uses AI selectively. Adaptive came out ahead by **0.96 points out of 100**.

A review of the model found three problems:

1. Social time was counted more than once in the score.
2. Retirement cuts were applied to people who had already retired.
3. The assumed time saved at work was 11.5%, against a survey benchmark of 5.4%.

With all three fixed, the advantage became **−0.07 points**. In a separate population of 10,000 fictional US adults, it fell from 1.59 to 0.29.

The original model was kept, the corrected version was published beside it, and the change was documented. These numbers describe a simulation, not real people. See the [version 2 notes](../science-integrated-v2/README.md).

## How quality is checked

- All 2,187 combinations of the seven answers are run, and all 28 profiles can be reached.
- The dashboard is tested in Chromium, Firefox and WebKit.
- The research index is rebuilt from its source files and compared with the published version.

## What is still missing

- Independent scientific and accessibility reviews have not been done. The beta launched without them, and the [review brief](INDEPENDENT-REVIEW.md) says so.
- No usage or completion figures have been published yet.
- Some of the older simulation code is dense and needs refactoring.

## How AI was used

AI coding assistants, including Claude, contributed code, tests, documentation and review. This case study was drafted by Claude from the repository's records. Vincent Braga sets the scope and approves releases.
