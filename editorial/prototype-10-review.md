# The Human Equation · Creative Prototype 10

**HE-CP10 · Review only.** Keep production and research unchanged. The creative branch at 2079564 is an ancestor of the baseline bf709b1, which includes the two subsequent Prototype 09 accessibility fixes. This candidate changes the existing beta. The founder retains the release decision.

## Review the experience

Download this branch, extract the folder and open beta/index.html. Keep all files under beta together. No server, build, account or external font is required. Explicit links to the research dashboard or GitHub still need a connection. The two packaging workflows now copy the directory. The manual Pages gate is unchanged.

Try the family-time choice, reflect on the trade-off and export the summary. Complete the profile quiz and save the PNG. Compare two AI routines in the check-in. Verify that the evidence view explains the distinction between fictional stories, simulated populations and empirical studies.

## Decision and evidence register

These are advisory perspectives applied by one assistant, using AI-PDOS 2.0 draft specifications at c286ebf4 and HR AI Factory skills. No live factory agents, independent reviewers or consumer participants were activated. The supplied positioning and simulated panel direction are design inputs. Consumer preference, conversion and willingness to pay remain untested.

| Perspective | Question and decision | Confidence and review need |
| --- | --- | --- |
| A00 orchestration, A12 commercial strategy | What should visitors try first? Open a fictional decision directly, with no sign-up or new tracking. | High confidence in implementation. Test comprehension and interest before any commercial claims. |
| A06 customer discovery, A05 behavioral science | Can visitors see what a choice costs? Show the original trade-offs and keep choices reversible. | Hypothesis only for general audiences. Check for perceived judgment or implied predictions. |
| A03 design thinking, HR Creative Direction | How can the brand invite reflection? Use the crossroads image, a quiet headline and a mobile menu with accessible controls. | Layout inspected. Founder to review imagery and brand fit. |
| A07 engineering, A04 scientific research | Can we split the payload safely? Local classic scripts retain file access and exact serialized observations. Shared card data preserves PNG downloads. | High for the tested baseline. This is a preservation check, with no new validation of scientific methods. |
| A10 governance, HR Research | What evidence and privacy boundaries apply? Keep explicit simulation limits and tab-local state. Only fictional fixtures used. | No participant data or new external claims. Review download and device sharing guidance. |
| A09 QA, HR Quality Assurance | What could fail? Check missing assets, keyboard navigation, downloads, narrow layouts and contrast. | Automated checks are partial. Independent accessibility and device review remain open. |

## Reproduction

Run from the repository root with the baseline commit in Git history. Use Python 3 and Playwright with Chromium installed for the browser test.

```sh
sha256sum --quiet -c SHA256SUMS
python scripts/check_prototype_10.py
python scripts/test_prototype_10.py
```

The static check compares all three data payloads with the pinned HTML, the CSV and observations with repository originals, both old card sets with the new shared set and the main application logic with its source. The offline browser test compares one sample path across both versions, including six downloads, and checks top-level overflow at five widths from 320 to 1440 pixels. These checks passed locally in Chromium. An axe-core 4.10.3 scan reported no violations in the seven initial route states under WCAG 2.0 and 2.1 A/AA tags. Dynamic states, embedded content and photo contrast need manual review. No conformance certification is implied.

## Assets and release gate

The crossroads scene is an AI-generated illustration in photographic style. The friends photograph is a local copy from [Unsplash](https://images.unsplash.com/photo-1529156069898-49953e39b3ac?w=1000&q=85) under the [Unsplash license](https://unsplash.com/license). Confirm rights and any required releases for the intended public use before launch. Existing artwork remains unchanged.

**Update, 24 December 2026:** the founder states that the crossroads image (`beta/assets/crossroads.webp`) was created with ChatGPT. Under [OpenAI's Terms of Use](https://openai.com/policies/row-terms-of-use/) effective 1 January 2026, users own their output as between them and OpenAI, where the law allows. Similar output may be generated for others, and output must not be presented as human-made. The account type and creation date are not recorded here. This note is not legal advice.

Request a separate scientific reviewer and accessibility reviewer before founder sign-off. If a regression is found, retain the current beta and revise the branch. For rollback after a future merge, revert the full change including packaging and checksums together.
