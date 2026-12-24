# the-human-equation
Central repository for The Human Equation — research, intellectual property, frameworks, documentation and development.

---

# The Human Equation · v1.1.0-beta

**The science of living. The possibilities of intelligence.**

An exploratory computational research and data-visualization project using **1,000 fictional adults**, **52 experiments**, and a ten-year synthetic AI decision model. Its purpose is to help the general public explore personal priorities, the costs and benefits of AI, and what data can—and cannot—tell us about life decisions.

**Be curious about data. Be conscious about AI. Be intentional about life.**

## Explore

- [Open the interactive lab](https://vincebraga.github.io/the-human-equation/)
- [Model definitions and assumptions](MODEL.md)
- [Assumptions register](ASSUMPTIONS.md) — documented model inputs, rationale gaps and sensitivity coverage.
- [Conceptual framework: AI and human value](CONCEPTUAL-FRAMEWORK.md) — five engagement strategies, seven life dimensions and potential value creation and erosion.
- [Download the unchanged V4 history](https://github.com/VINCEBRAGA/the-human-equation/releases/download/v1.0.0-beta/THE-06-full-history-release.zip) and extract it at the repository root.

- [US synthetic adult population v1.1](science-us-v1/README.md): 10,000 fictional US adults calibrated to published statistics, with Human Equation results for each person. The dashboard and 52 experiments still use the original 1,000 adults. Independent review pending.
- [Interactive dashboard](dashboard/index.html) — self-contained HTML with 52 chart views and individual fictional profiles. On GitHub Pages this is published at the site root.
- [52 LinkedIn editorial drafts](editorial/posts.md) — drafts requiring review before posting.
- [Research index and models](human-equation-release/README.md) and [model reproducibility](research/README.md).
- [Experimental assumptions and scientific caveats](SCIENTIFIC-LIMITATIONS.md).
- [Original core framework](01-core-framework/README.md) — preserved without modification.
- [Full dataset rebuild instructions](science-v4/README.md).

## Rebuild the full synthetic history database

The source repository **intentionally excludes** `science-v4/life.sqlite` (approximately 121 MB), which exceeds GitHub's 100 MiB single-file push limit. The 1,000-person `science-v4/people.csv` and relationship network `science-v4/relationships.csv` are included, along with the deterministic history builder, model source and derived results. The builder reads the frozen population and network; it does not reconstruct their original generating distributions or correlations. Run `python science-v4/build.py` to regenerate the large database locally (this operation also runs stress cases and writes derived files). The linked ZIP contains the frozen history database.

See [reproduction instructions](research/README.md) for required inputs. To reproduce the research index use `python human-equation-release/build_release.py` (see folder README). To rerun eight model batches from frozen inputs: `python research/reproduce.py` (see [limitations](SCIENTIFIC-LIMITATIONS.md)). To rebuild the HTML: `python dashboard/build.py human-equation-release/research_index.sqlite`.

## Install and test

Run `python publication_verify.py` from the repository root before using the V5 database. It restores `science-v5/extensions.sqlite` from the included gzip file if missing and checks its SHA-256 before writing it.

```bash
python -m pip install -r requirements.txt
python -m compileall -q dashboard research science-v4 science-v5 science-integrated science-batch3 science-batch4 science-batch5 science-corrections science-corrections2 science-execution science-validation
python dashboard/test_browser.py  # requires browser engines installed via Playwright
python dashboard/test_interactions.py
```

## Scope, scientific status and intellectual property

**This project is not empirical research into real people and cannot predict individual life outcomes.** All simulated findings depend on assumed equations, utility weights, outcomes and policy heuristics. See [SCIENTIFIC-LIMITATIONS.md](SCIENTIFIC-LIMITATIONS.md) before drawing conclusions. Reproducibility is not independent validation. Check the [scientific review](research/review/README.md) and [current publication decisions](research/experiment_register.csv) before using any editorial draft.

Original `01-core-framework/` materials retain the original **all-rights-reserved** statement. Newly contributed source code is licensed under [MIT](LICENSE) except as expressly excluded. Newly released fictional datasets are under [CC BY 4.0](DATA-LICENSE.md). Original brand assets, project names, visual identity, LinkedIn content and videos are not relicensed; see [BRAND-RIGHTS.md](BRAND-RIGHTS.md). Third-party components retain their own licenses. The purpose of these scoped licenses is to avoid changing the existing core's rights without consent.

## Deployment

The Pages workflow accepts manual dispatch from main after the research and browser checks pass. To preview the research dashboard with both additions, run `python dashboard/publish_assumptions.py public/research` followed by `python dashboard/publish_framework.py public/research --staged`. Open `public/research/index.html`.
