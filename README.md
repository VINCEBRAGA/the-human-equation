# Lifny · The Human Equation

**A free two-minute quiz about what you make time for, backed by an open simulation lab.**

[![Tests](https://github.com/VINCEBRAGA/the-human-equation/actions/workflows/dashboard.yml/badge.svg?branch=main)](https://github.com/VINCEBRAGA/the-human-equation/actions/workflows/dashboard.yml)

**[Try it at lifny.com →](https://www.lifny.com)** · [Read the case study](docs/CASE-STUDY.md) · No sign-up · Public beta

![Lifny on a phone: the home page, the first quiz question and an illustrated result](docs/images/lifny-screens.jpg)

## What it does

Seven everyday choices lead to one of 28 illustrated profiles and one small change to try this week. Visitors can also compare trade-offs, plan how to use time saved by AI, and save or share their result.

It is a tool for reflection. It is not a personality test or a prediction, and the site says so.

## Highlights

| Area | What to look at |
|---|---|
| **Product** | A mobile-first quiz with tie-breaker questions, shareable cards and a weekly plan |
| **Front end** | Plain HTML, CSS and JavaScript, with no framework or build step. Card images and research data load only when needed |
| **Privacy** | No accounts. Quiz answers stay on the visitor's device, and analytics are off until the visitor allows them |
| **Testing** | All 2,187 combinations of the seven answers are checked on every push. The research dashboard is tested in Chromium, Firefox and WebKit |
| **Data** | 52 Python experiments on 1,000 fictional adults, with checksummed inputs and an automated rebuild check |

## Good places to start reading

- [`beta/life-chart.js`](beta/life-chart.js): input validation and the model behind the spider chart
- [`beta/load.js`](beta/load.js): on-demand loading of images and research data
- [`scripts/test_prototype_11.py`](scripts/test_prototype_11.py): browser tests for layout, quiz paths and downloads
- [`research/verify_build.py`](research/verify_build.py): rebuilds the research index from scratch and compares it with the published version
- [`SCIENTIFIC-LIMITATIONS.md`](SCIENTIFIC-LIMITATIONS.md): what the simulation can and cannot show

## Run it locally

```bash
git clone --depth 1 https://github.com/VINCEBRAGA/the-human-equation.git
cd the-human-equation
python -m http.server 8000 -d beta
```

Open <http://localhost:8000>. To run the quick checks (Python 3.12 and Node):

```bash
pip install numpy==2.3.5 pandas==2.2.3
python publication_verify.py
python research/verify_build.py
node scripts/test_lifny_week.cjs
```

## Repository map

| Folder | Contents |
|---|---|
| `beta/` | The live Lifny site |
| `scripts/` | Site tests and the single-page build |
| `dashboard/` | Interactive research dashboard and its tests |
| `research/` | Reproduction, robustness checks and scientific review |
| `science-*/` | Simulation models and their frozen inputs and results |
| `docs/` | [Research guide](docs/RESEARCH-GUIDE.md), validation plan and release gates |
| `01-core-framework/` | The original written framework |

The `science-*` folders keep their original names because the reproducibility checks verify them by path.

## How AI was used

**AI orchestration by Vincent Braga**

Vincent sets the scope and approves releases. AI coding assistants, including Claude, contributed code, tests, documentation and review, and some commits carry Claude's name. The rules they work under are in [`AGENTS.md`](AGENTS.md).

## Limits

- Every person in the data is fictional, and the results depend on assumed equations.
- The models have not been validated against real people or independently reviewed. See the [gate tracker](docs/GATE-TRACKER.md).

## License

Code is [MIT](LICENSE). Fictional datasets are [CC BY 4.0](DATA-LICENSE.md). The core framework, brand and editorial content are [all rights reserved](BRAND-RIGHTS.md).
