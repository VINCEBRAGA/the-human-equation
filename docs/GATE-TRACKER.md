# Release gate tracker

Position on trial: an AI literacy and reflection tool, not a life predictor.
Gates come from [RELEASE-GATES.md](RELEASE-GATES.md). Assessed 24 December 2026 at `main` 6043be6 by Claude, which also wrote models v2 and v3. **This is not an independent review.** A pass here means recorded evidence exists, not that a qualified person signed off.

**Overall: no gate passes in full. Release as a finished product is blocked.**

## Exception on record
The public beta went live on 24 December 2026 without the scientific or accessibility review. [INDEPENDENT-REVIEW.md](INDEPENDENT-REVIEW.md) records Vincent Braga’s decision. The gates have no exception process, so Vincent should either confirm this as a time-limited exception with an end date, or pause the beta.

| Gate | Requirement | Status | Evidence | Reviewer | Date |
|---|---|---|---|---|---|
| **Scope** | Approved issue | Not run | Vincent Braga approved the work in conversation. No issue filed. | None | |
| | Baseline, bounded diff, rollback plan | Pass | Recorded in PRs #35 and #37 | Claude (author) | 2026-12-24 |
| | Independent review | Not run | v2 and v3 were written and checked by the same AI. PR #43 combined work prepared separately, also with AI help | Not assigned | |
| **Research** | Frozen inputs and checksums | Pass | `publication_verify.py`. `SHA256SUMS` does not list the US, v2 or v3 folders | Automated | 2026-12-24 |
| | Reproducibility | Pass | v1 results reproduced exactly; `research/verify_build.py` | Automated | 2026-12-24 |
| | Matched comparisons | Pass | Same people and seeds across policies | Claude | 2026-12-24 |
| | Uncertainty | Fail | Random seeds are tested. Uncertainty in assumptions is only partly covered and can reverse results | Claude | 2026-12-24 |
| | Independent scientific review | Not run | [Reviewer pack](REVIEWER-PACK.md) ready. The [register](../research/review/README.md) holds no approvals for any of the 52 | Not assigned | |
| | Synthetic outputs labeled | Pass | Site, dashboard and all 52 drafts say so | Claude | 2026-12-24 |
| | Claims match evidence | Fail | [Claims review](CLAIMS-REVIEW.csv): 15 of 52 drafts still need a change, down from 22 before PR #43 | Claude | 2026-12-24 |
| **Product** | Regression, three browsers | Pass | [CI run 51587450935](https://github.com/VINCEBRAGA/the-human-equation/actions/runs/51587450935) covers the dashboard. PR #43 reports 128 local Chromium checks of the beta, not in CI and not in Firefox or WebKit | Automated | 2026-12-24 |
| | Mobile | Pass | Dashboard tested at 390 px in the same run. PR #43 says physical iPhone and native sharing still need a person | Automated | 2026-12-24 |
| | Accessibility | Not run | Automated axe-core scans only | Not assigned | |
| | Performance | Not run | No measurements found. The dashboard page is 6.5 MB | Not assigned | |
| | Negative cases | Pass | PR #43 reports 10 fault scenarios passing locally. Not in CI | Author's report | 2026-12-24 |
| **Security and privacy** | Input handling, dependencies, least privilege | Not run | CodeQL passes. No wider review found | Not assigned | |
| | Consent, deletion, participant storage | Not run | No participants yet. Required before a pilot | Not assigned | |
| | Qualified review | Not run | None found | Not assigned | |
| **Deployment** | Isolated routes, same-revision CI | Pass | The publish workflow runs the checks first | Automated | 2026-12-24 |
| | Rollback rehearsal | Not run | None found | Not assigned | |
| | Final release approval | Not run | Given for the beta, not for a finished product | Vincent Braga | |
| **Commercial** | Customer evidence | Not run | None found | Not assigned | |
| | Pricing hypotheses tested | Not run | None found | Not assigned | |
| | Support, legal, IP and privacy review | Not run | License scopes are documented; no qualified review found | Not assigned | |
| | No consequential ranking or unsupported predictions | Fail | Five site questions still read as personal, such as "How close are you to average?" | Claude | 2026-12-24 |

"None found" means not found in this repository. Update the row if evidence exists elsewhere.

## Who can unblock what
| Needed | Who | What to do next |
|---|---|---|
| Claim changes | Vincent Braga | Approve or edit the wording in the claims review |
| Scientific review | Simulation or quantitative social science expert who did not build the models | Send the reviewer pack |
| Accessibility review | Accessibility specialist, ideally with disabled testers | Use the brief in INDEPENDENT-REVIEW.md |
| Privacy, legal and IP review | Qualified professional for the places you will operate | Before any pilot or sale |
| Customer and pricing evidence | Vincent Braga, with consenting participants | After the privacy review |
| Performance, negative-case and rollback evidence | Engineering | Can start now |
