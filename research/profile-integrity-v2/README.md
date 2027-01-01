# HE-V2 · Scientific Evidence & Profile Integrity

Review owner Vincent Braga · Draft based on `fcc8ff4473b5c35983d2cfcd9f3a4a00cd1314c1` · 25 December 2026

## Review order

1. Inspect [changes to questions and scoring sensitivity](sensitivity.md). Compare the duplicated and omitted pairs, position balance, ties and edits with no common leading choice. A more balanced design can still produce unstable results. The scoring rule stays at one point per answer.
2. Check [all 28 readings](profiles.md) against the [actual text](../../beta/profiles-data.js). Every additional explanation is a hypothesis for the reader to consider.
3. Review the evidence register below and challenge the link from a particular choice to a broader idea. Review the [empirical protocol](validation.md) separately before any recruitment.

## Claim register

The [source records](../../beta/profile-research.js) are the single register used by the site. Each stable ID links a topic, citation, author and date where available, design, plain-language finding and limit. The ID lists below identify the sources shown in each reading. Blends use the union plus `values`. The library also offers further reading. Evidence applies to the concepts in this table. The names, scoring, stories, alternative interpretations, weekly suggestions and AI prompts are editorial.

| Reading | Evidence IDs | Supported interpretation | Unresolved inference |
|---|---|---|---|
| Meaning | purpose, meaning-1 | Purpose, coherence, significance and the difference between seeking and experiencing meaning | Recording a memory does not measure purpose |
| Money | money, bureau, money-1 | Current financial stress, expected security and room to absorb a shock | Choosing extra pay or savings cannot reveal hardship |
| Wellbeing | rest, wellbeing-4 | Recovery after work includes multiple experiences | Choosing rest cannot assess overall health |
| Connection | needs, connection-4 | Relatedness and everyday social interaction | Contact frequency cannot establish belonging |
| Growth | needs, growth-2 | Competence and personal growth initiatives | Trying one recipe cannot assess a growth mindset |
| Freedom | needs, freedom-1 | Autonomy and personally endorsed choices | Keeping time free may reflect fatigue |
| Contribution | helping, contribution-3 | Helping and wellbeing can be related and motivation may matter | A volunteer choice cannot establish altruism |
| All blends | values | Goals can reinforce or compete with one another | The theory does not derive these pairs |

Review scope is a curated literature selection, not a systematic review. Searches used topic terms and publication titles, publisher pages, DOI records, accessible papers, indexed abstracts and an agency source. We included theory, methods, specific studies, syntheses and differing findings. Full text was not available for every entry. Recheck the original work and its applicability before endorsing any substantive claim. The 52 simulations use fictional observations and cannot validate the quiz.

## Acceptance and safeguards

Run `python3 research/profile-integrity-v2/sensitivity.py` and `python3 scripts/test_profile_browser.py` with the repository browser dependencies. Require 21 unique pairs, each priority in every answer position once, all 28 readings reachable, no raw answers in reference links and an accessible library across tested widths. The latter suite exercises 2,187 paths and counts 9,261 possible states per engine. It renders representative paths for each profile. Device and assistive technology checks and human scientific review remain open.

A00 coordinated the review. A01/A02 and A07 examined the scoring design, A03/A05/A13 developed the visitor wording, A04 reviewed sources, A06/A11 framed disconfirmation, A08 checked delivery and A09/A10 challenged implementation and claims. These are AI-assisted perspectives. The sensitivity author also performed structural tests and the editorial author rechecked the audit. Neither is independent human review.

No tracking, participant records, model changes, deployment workflow changes or recruitment. Test on an isolated branch. Keep the current release until qualified reviewers complete their review and Vincent Braga approves the change. Close the draft to discard it, or revert the complete change including its asset versions and checksums if later merged. Never interpret a saved V1 answer letter sequence as V2 data.
