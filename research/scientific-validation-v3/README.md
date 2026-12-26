# The Human Equation • Scientific Validation V3.0

**Research draft • 26 December 2026 • HOLD**  
Owner Vincent Braga · AI-assisted technical review · Independent scientific sign-off pending

**Recommendation** — Revise [PR #51](https://github.com/VINCEBRAGA/the-human-equation/pull/51). Keep the current free profile separate from a future voluntary study. No enrollment or collection is enabled. None of the 52 experiments has scientific publication approval. The 28 readings remain prompts for reflection.

## Start here

| Review question | Read | Decision |
|---|---|---|
| Do the six headlines hold up? | [Six narrower findings and replay instructions](Reversals.md) | Replace generalizations with specific simulated comparisons. Keep originals frozen. |
| Does the international evidence validate the quiz? | [Review of PR #51](Review-51.md) | No. Three survey predictors and one outcome do not test the seven-choice quiz. |
| What needs editing in the library? | [48-row audit](reference-audit.csv) and [proposed edits](proposed-library.diff) | Keep 38 summaries, qualify eight and correct two. Edits are a text proposal only. |
| Should we ask more questions? | [Study proposal](Study.md) and [closed preview](study-preview.html) | Keep seven free choices. In a separate study, add independent comparisons and optional repeat testing. Open the downloaded HTML locally to view. |
| How can we compare future volunteers with simulations? | [Forecasts](benchmark.csv) and [calculation](benchmark.py) | Freeze the predictions before collecting any responses. Compare groups and uncertainty without assigning a synthetic twin to a person. |

**What changed our interpretation.** The synthetic US network was already fragmented before targeted removal. In the activity comparison, 75.2% had different fastest modes when Human-led counted, while only 27.0% had two or more distinct AI modes among their fastest choices. All 20 final Adaptive cohort means reproduced. A single alternative assumption about who keeps saved work time can change the sign.

## Reference audit

The audit follows the [reviewed library order](https://github.com/VINCEBRAGA/the-human-equation/blob/f467599c6a5c96b035895e520755410a14fdec98/beta/profile-research.js). Each record links the original source, evidence consulted, scope of checking, editorial decision and specific next action. Source checking combined bibliographic records, abstracts, official summaries and selected passages. This was not a systematic review or an exhaustive full-text review. Citation accuracy is separate from evidence about an individual.

- **Correct 12 and 45.** [Brüggen et al.](https://doi.org/10.1016/j.jbusres.2017.03.013) include perceived financial freedom and desired living standards now and in the future. [Aknin et al.](https://pubmed.ncbi.nlm.nih.gov/32250135/) used an actual purchase in one experiment and recall in two. Report the mixed findings.
- **Qualify 3, 10, 15, 21, 27, 37, 39 and 40.** Narrow the constructs, distinguish associations from individual change, and clarify study designs and academic outcomes. The CSV contains additional source links for contextual caveats. Do not count a reanalysis of the same sample as an independent replication.
- **Keep 38 within scope.** This decision means the inspected evidence supports the limited wording. No item validates a profile assignment or provides a causal coefficient for an AI intervention.

The proposed diff targets the frozen beta source. It is outside the deployed files and has not been applied to the website. If approved for subsequent integration, update all affected delivery artifacts, cache references, checksums and tests in a separate change. Review the additional caveat sources before extending the library.

## What was checked

[Public baseline](https://github.com/VINCEBRAGA/the-human-equation/tree/f467599c6a5c96b035895e520755410a14fdec98) · [PR #51 input](https://github.com/VINCEBRAGA/the-human-equation/tree/71a7e2e9da418018f161ec71e57c0d1a6fde6217)

From this directory set BASE and PR51 to separate trusted checkouts of the exact revisions above. Keep original line endings. Inspect the files first. The replay scripts import modules from PR51, so use a clean offline environment with no secrets. Checks used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0.

```sh
python3 -B verify.py "$BASE"
git -C "$BASE" apply --check "$PWD/proposed-library.diff"
python3 -B replay_six.py "$PR51"
OPENBLAS_NUM_THREADS=1 python3 -B replay52.py "$PR51"
python3 -B replay_global.py "$PR51"
python3 -B benchmark.py "$BASE" "$PR51" > /tmp/he-v3-predictions.csv
cmp /tmp/he-v3-predictions.csv benchmark.csv
```

| Check | Outcome |
|---|---|
| 48 library IDs, URLs, original findings, limits, decision counts and suggested fields | Passed against baseline. Manual review still required. |
| Stored US summaries and selected regeneration | 52 summaries from 1,040 rows, 300 stage comparisons and 20 final Adaptive differences matched. No full rerun of all 52. |
| International sensitivity | Complete-case totals agreed. Excluding Brazil before selection and refitting without Iraq preserved the specific pass decisions. Raw WVS records were not accessed. |
| New response forecasts | Exact enumeration and two simulations of 20,000 synthetic response patterns per rule, seven responses each. Aggregate output reproduced byte for byte. |
| Closed preview | Chromium headless at 320, 390, 810 and 1440 CSS pixels. All four disclosures opened from the keyboard, no document overflow and no automatic network requests. |
| Proposed diff | Applied to a temporary copy, syntax checked. In isolated Chromium with network blocked, seven first-option choices, a tied lead and a selected blend displayed research before and after edits without network requests. |
| Outstanding | Full integration and deployment tests, other browsers, assistive technology, devices, human psychometric assessment, independent scientific review, rights, ethics and privacy clearance. |

## Review boundaries

Product research, behavioral science, design, engineering, editorial, QA and governance perspectives informed the work. Separate AI reviews covered the two halves of the evidence library and US replay, with a further challenge to international methods and study privacy. Shared model or tool use can leave shared blind spots. These roles cannot confer human approval.

All additions are confined to this research directory. There are no runtime, workflow, scoring, feedback, licensing or register changes. No participant data, survey data files or commercial repository files are included. No paid service or live agent activation is required. Close the draft to decline it. A later rollback would remove this directory alone. Founder approval, qualified external review and the [project release gates](../../RELEASE-GATES.md) remain separate.
