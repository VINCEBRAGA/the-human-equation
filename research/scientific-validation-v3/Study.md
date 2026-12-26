# Two routes, one free profile

**Decision requested** • Review a design only. Enrollment is closed. Do not reuse past answers or feedback. No recruitment, participant data, payments, provider, storage or consent mechanism are authorized by this draft.

## What can the existing answers tell us?

The seven choices give one count to one of three priorities each time. Every priority appears three times and every pair meets once. There are only seven points to share, so one priority's gain necessarily constrains the others. A low count could reflect circumstances or the alternatives on offer. It cannot measure an absolute deficit.

At [the reviewed version](https://github.com/VINCEBRAGA/the-human-equation/tree/f467599c6a5c96b035895e520755410a14fdec98/beta), profile.js keeps answers and tie decisions in page memory. The result and My Story can display them. Two people using one device can compare them. The user can save, print or share. feedback.js sends a message and receipt only on explicit submission. We found no automatic research upload of the seven choices. Hosting logs and voluntary feedback are separate from study observations. This review does not certify all browser or server behavior.

If separately consented and recorded, seven answers would allow comparison of item frequencies, ties and choice patterns. They alone cannot demonstrate profile accuracy, repeatability, causal benefit, or agreement with actual hours saved. A model scored against its own inputs can look accurate by construction.

## The smallest useful design

**Free profile.** Keep all readings, tie choices and skipping the study free. No account, study tracking, automatic sharing or required agreement. Offer a quiet link to learn about the study, with no quiz parameters in the link. Someone who has seen a result may take part in usability work, but cannot enter the primary blinded comparison as a first-time participant.

**Separate study.** Offer an equally clear entry before any result. Open a clean, dedicated session only after the study has approval and valid consent. Never import the free session. A shared-device second player requires a new session and their own decision. No dual-player mode, analytics or feedback integration in research. No preselected consent. Declining returns to the free experience without disadvantage.

### Proposed prompts and order

| Stage | Question or task | Why it matters |
|---|---|---|
| Eligibility | Are you eligible under the approved adult protocol? Have you seen any Human Equation readings before? | Limit prior exposure. Do not request a date of birth. |
| Before any result | Answer the existing seven choices in the frozen order. Allow skipping. | Preserve the tested instrument. Keep ties before any person selects a winner. |
| Independent check | Which two priorities matter most to you this week? Pick the first and second, or say it depends. | Compare an explicit ranking to the choices. This is convergent self-report, still susceptible to priming. |
| Context | Did a constraint drive any answer? Choose time, money, responsibilities, another reason, none or prefer not to say. | Explore why a stated preference might differ from a feasible choice. No free text. |
| Comparison | Which reading better describes your priorities this week? A, B, both, neither or skip. | Compare a matched reading with a plausible alternative before showing the result. |
| Optional repeat after 7–14 days | Repeat the same seven items without the earlier answers. Has anything important changed since then? | Separate stability from changed circumstances. No reminder without separate permission. |

Test ordering effects in development. Rank prompts can prime choices if asked first, and echo them if asked later. Freeze one order before confirmation. The two extra checks may be skipped. Never fill missing items from synthetic records.

## What would count as evidence?

Start with the existing [validation plan](https://github.com/VINCEBRAGA/the-human-equation/blob/f467599c6a5c96b035895e520755410a14fdec98/research/profile-integrity-v2/validation.md). Conduct two formative rounds of 6–8 adults only after approval. Ask what an answer meant before explaining the score, whether a tie was clear and what a citation can establish. Exclude those volunteers from confirmation. Revise if people mistake preference for a diagnosis or a simulation for a prediction.

1. Freeze wording, eligibility, scoring, comparator pool, analysis, precision or power calculation, smallest useful advantage and stop rule in a public preregistration before confirmation. Version this separately from the AI and time-use models. Treat this document as a proposal.
2. For a clean first test, restrict the primary analysis to first-time, complete, unique-lead responses and the single reading. Freeze one matched alternative-selection rule among plausible nonwinning dimensions. Match length, tone and positivity. Remove labels, art, citations, explicit answer echoes and distinguishing clues. Randomize left/right order. Show the full result only after the comparison. Always offer both, neither and skip. Report exclusions and tie rates prominently. This narrower primary question cannot validate all 28 profiles.
3. Score matched alone +1, alternative alone −1, both or neither 0. Report the four proportions, mean difference and participant-level bootstrap 95% interval. Keep skips missing, show completion and bound the mean if all missing favored either side. Require the lower bound to exceed the preregistered useful advantage. Otherwise report uncertainty or adverse evidence. Do not stop after a favorable week.
4. Analyze self-selected leads and blends separately. For blends compare two equally plausible readings sharing the same lead. Self-selection and memory limit inference. Do not pool these into the main result. Plan sufficient samples per profile before individual claims, with multiplicity control. Check wording, language and response order before subgroup comparisons.
5. For repeats, compare exact lead and blend agreement, raw tied-set overlap and item agreement to shuffled participant pairings. Resample people, keeping both sessions together. Report loss to follow-up and separate changed circumstances. Consent to linkage is optional. Unlinked monthly cohorts measure different groups, never personal change.

## Synthetic comparison over time

[benchmark.csv](benchmark.csv) contains **predictions only**. No visitor records. The simulator has priorities but does not answer quiz questions. We propose two transparent translations of the same PR #51 priority draws, plus an equal-choice baseline. Each synthetic cohort uses its original seed from 3000 through 3019 and contains 1,000 draws. The proportional strategy uses a separate random sequence, seed 20261226. No person's synthetic identity is matched to a visitor.

| Rule | What it does | Tied lead before manual choice |
|---|---|---:|
| Equal choices | Enumerate every answer pattern once | 1,200 / 2,187 (54.87%) |
| Highest weight | Always select the strongest priority offered | 0 / 20,000 (0%) |
| Proportional | Choose in proportion to the three offered weights | 9,315 / 20,000 (46.58%) |

The deterministic result is mechanical. The highest priority wins all three appearances and beats every competitor once, so none can also score three. A human tie would challenge that response rule. It would say little by itself about whether the underlying priorities are meaningful. The structural 54.87% is not an observed visitor rate.

Before looking at responses, freeze each rule and forecast the 21 question-option proportions and pre-choice tie rate. With future approval, compare each complete volunteer's chosen options with each rule's predicted proportions using the mean of seven multiclass Brier scores (sum of squared differences across the three options per question, lower is better). Compare paired differences to equal choice. Show absolute gaps by item, observed tie rates, counts, uncertainty and incomplete sessions separately. Use participant-level resampling and prespecified minimum reporting cells. Never label profile agreement as predictive proof.

Review aggregates at predetermined intervals with instrument version, eligibility, recruitment route, denominators, attrition and uncertainty. Keep identical cohorts for paired model comparisons. If fitting a replacement, develop on an earlier cohort and freeze it before a later untouched cohort. No automatic learning or changes to public scores. Self-selection, language, access and repeated visitors may distort trends. More observations reduce random error but do not cure selection bias.

## Separate study for the AI claims

Question 3 assumes a time saving. It cannot estimate one. A later diary could ask about a comparable task without AI, setup and checking time, failures, actual time with AI, who kept the minutes saved and any incremental cost. Include zero and negative savings. Compare like tasks where possible. A randomized, counterbalanced task comparison would address a different question from an observational diary. Neither a short quiz nor a short diary establishes ten-year utility, network resilience or all 52 experiments.

## Before anyone can join

Obtain scientific, ethics, rights and privacy review for the settings and jurisdictions involved, followed by founder approval. Select and disclose the operator, purpose, risks, participant contacts, time commitment, withdrawal route, exact retention and backup deletion dates, irrevocable aggregation point, data uses and intended reporting. Use a separate private store with access restrictions and tested deletion. Keep any follow-up contact separate from responses. Do not describe linked responses as anonymous. Use random study codes, versioned consent, study wave, instrument version, option IDs, assigned order, tie decisions and responses only as needed. Minimize logs. Exclude names, exact location, IP-based linkage, device fingerprints, health details and financial amounts. Never put participant rows in GitHub, the feedback inbox, analytics or AI prompts.

Pilot consent comprehension, refusal, partial completion, repeat linkage, shared-device reset, withdrawal and deletion with synthetic records first. Stop on disclosure, misleading results or consent failures. A failed check keeps enrollment closed. [General informed consent guidance](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/informed-consent/index.html) provides background. Applicability requires separate review.
