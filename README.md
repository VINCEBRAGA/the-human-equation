# the-human-equation
Central repository for The Human Equation — research, intellectual property, frameworks, documentation and development.

---

# The Human Equation · v1.0.0-beta

**The science of living. The possibilities of intelligence.**

An exploratory computational research and data-visualization project using **1,000 fictional adults**, **52 experiments**, and a ten-year synthetic AI decision model. Its purpose is to help the general public explore personal priorities, the costs and benefits of AI, and what data can—and cannot—tell us about life decisions.

**Be curious about data. Be conscious about AI. Be intentional about life.**

## Explore

- [Dashboard and verified assembly instructions](dashboard/payload/README.md) — original self-contained HTML with 52 chart views and fictional profiles. Run `python dashboard/assemble.py` to reconstruct `dashboard/index.html`; the Pages workflow assembles it before deployment.
- [52 LinkedIn editorial drafts](editorial/posts.md) — drafts requiring review before posting.
- [Research index and models](human-equation-release/README.md) and [model reproducibility](research/README.md).
- [Experimental assumptions and scientific caveats](SCIENTIFIC-LIMITATIONS.md).
- [Original core framework](01-core-framework/README.md) — preserved without modification.
- [Full dataset rebuild instructions](science-v4/README.md).

## Rebuild the full synthetic history database

The source repository **intentionally excludes** `science-v4/life.sqlite` (approximately 121 MB), which exceeds GitHub's 100 MiB single-file push limit. The 1,000-person `science-v4/people.csv` and relationship network `science-v4/relationships.csv` are included, along with the deterministic original generator, model source and derived results. Run `python science-v4/build.py` to regenerate the large database locally (this operation also runs stress cases and writes derived files). The complete release-candidate research ZIP may be distributed separately as a GitHub Release asset, but is **not** present in Git history.

To reproduce the research index: `python human-equation-release/build_release.py` (see folder README). To rerun eight model batches from frozen inputs: `python research/reproduce.py` (see [limitations](SCIENTIFIC-LIMITATIONS.md)). To reconstruct the original dashboard artifact without a database: `python dashboard/assemble.py` (verifies the original SHA-256). To regenerate it from model outputs: `python dashboard/build.py human-equation-release/research_index.sqlite` (requires the research index database).

## Install and test

```bash
python -m pip install -r requirements.txt
python -m compileall -q dashboard research science-v4 science-v5 science-integrated science-batch3 science-batch4 science-batch5 science-corrections science-corrections2 science-execution science-validation
python dashboard/assemble.py  # verifies and produces dashboard/index.html
python dashboard/test_browser.py  # requires browser engines installed via Playwright
python dashboard/test_interactions.py
```

## Scope, scientific status and intellectual property

**This project is not empirical research into real people and cannot predict individual life outcomes.** All simulated findings depend on assumed equations, utility weights, outcomes and policy heuristics. See [SCIENTIFIC-LIMITATIONS.md](SCIENTIFIC-LIMITATIONS.md) before drawing conclusions. Reproducibility is not independent validation. None of the 52 experiments has final scientific approval; editorial drafts are not yet publicly approved.

Original `01-core-framework/` materials retain the original **all-rights-reserved** statement. Newly contributed source code is licensed under [MIT](LICENSE) except as expressly excluded. Newly released fictional datasets are under [CC BY 4.0](DATA-LICENSE.md). Original brand assets, project names, visual identity, LinkedIn content and videos are not relicensed; see [BRAND-RIGHTS.md](BRAND-RIGHTS.md). Third-party components retain their own licenses. The purpose of these scoped licenses is to avoid changing the existing core's rights without consent.

## Deployment

GitHub Pages deployment is defined in `.github/workflows/pages.yml`. The repository owner must enable Pages from GitHub Actions, run the workflow and verify the live URL. The deployment should be treated as **unverified** until that succeeds. Videos are excluded from this beta distribution.
