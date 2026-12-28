# The Human Equation • Voluntary study design V3.1

27 December 2026 · Owner Vincent Braga · Public research draft · **Enrollment closed**

**Review decision requested.** Should the free profile and voluntary research use separate entrances? Our recommendation is yes. Keep the seven choices free and place the optional study before any result. Participants who already saw a reading cannot provide an unexposed first comparison. A study must never collect free quiz answers retrospectively.

| For review | Purpose |
|---|---|
| [Walkthrough](walkthrough.html) | Download and open locally. Follow Sam through a fictional comparison or go directly to the free example. The two paths are alternative first visits. No form, scripts, external links or participant inputs. |
| [Interview guide](Interview-guide.md) | Proposed two rounds of 6–8 adults to check understanding. Review prerequisites and stop conditions before considering any recruitment. |
| [Analysis rehearsal](stats/README.md) | Test the analysis with 20 invented edge cases and three frozen forecasts. Includes repeat participation, ties, alternative readings and skipped responses. |

### What this demonstrates

A single story can feel accurate because it echoes a choice. The proposed study asks whether the masked reading fits better than a similarly positive alternative. Sam's second-place tie does not change the single leading priority. The study comparison comes before revealing the result. The free route requires none of these extra tasks.

In the arithmetic rehearsal, 16 of 20 fictional examples give complete first-time choices, four have tied leads and 12 are eligible for the matched reading test. Ten give a verdict. The apparent advantage of +0.20 among those ten can fall to zero when both skipped verdicts count against it. This is why reporting all denominators matters. These examples were deliberately constructed. No human study or estimate of profile accuracy exists here.

### Scope and version

The [V3.0 proposal](https://github.com/VINCEBRAGA/the-human-equation/pull/60) remains a separate draft at 4f48febd8846040eec725c508912986576b1eda7. This review branches from [main after the spider chart](https://github.com/VINCEBRAGA/the-human-equation/tree/0d164d3107e05f11cefe2cf8a236e62e1e486958). It copies only the public synthetic forecast table from V3.0. Its hash is pinned in the rehearsal. No dependency on merging that draft.

The quiz has one added chart button since V3.0. Removing only that line restores the prior byte digest. All 21 answer mappings agree with the benchmark. The spider chart uses illustrative scores for current circumstances, goals and saved hours. Its results are excluded. The [quiz reset](https://github.com/VINCEBRAGA/the-human-equation/blob/0d164d3107e05f11cefe2cf8a236e62e1e486958/beta/profile.js#L221) and [chart clear operation](https://github.com/VINCEBRAGA/the-human-equation/blob/0d164d3107e05f11cefe2cf8a236e62e1e486958/beta/life-chart.js#L93-L111) are separate. A later study must isolate its session and verify clearing on shared devices. This is a code observation, not a report of an actual disclosure.

### Reproduce on the reviewed version

From this directory run the following with Python 3.12. A changed main checkout needs an explicit path to the pinned public baseline as the argument to check_preview.py.

```sh
python3 -B check_preview.py
python3 -B -m unittest discover -s stats -v
python3 -B stats/rehearse.py
```

Optionally run `python3 -B preview_browser.py` with Playwright and Chromium installed. Set HE_CHROME to an existing Chromium executable if needed. HE_CAPTURE enables local example screenshots. Code review and automated checks do not confer human approval.

| Evidence from local review | Status |
|---|---|
| Structural checks, five unsafe variants, score, version and benchmark mapping | Pass |
| Eleven statistical regression tests including all 2,187 possible paths | Pass |
| Chromium 158 headless, scripts disabled, 320, 390, 768 and 1280 CSS pixels | All six disclosures opened by keyboard, links stayed on the page, no horizontal document overflow or external requests. Closed status remained after reload. |
| Actual phones, screen readers, full public-site browser coverage, human studies, collection infrastructure, withdrawal and deletion testing | Not assessed by this rehearsal |

The AI work covered design, empirical methods, reproducibility, privacy and quality review. Independent human validation remains outstanding. The project [release gates](../../RELEASE-GATES.md) still apply. This directory changes no operational site, workflow, model, scoring, feedback, analytics or approval files. Nothing here authorizes consent, enrollment, storage, publication of scientific claims, deployment or commercial use. Close the draft to decline. If later merged, remove this isolated directory to roll back.
