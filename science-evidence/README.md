# Evidence database

`evidence.sqlite` links each of the 52 experiments to its equation, assumptions, published evidence, stored results, math checks and public claim. It shows how the models work and how well each part is supported. **It does not validate them.** The people are fictional, and no outcome has been tested on real people.

This revision corrects two subscription scenarios and clarifies the scoring rules. The original 52 experiment records are preserved. Independent review is pending.

## Look inside
Open the file in any SQLite viewer, or run:

    SELECT * FROM show_math WHERE week = 41;                    -- one experiment, with its equation
    SELECT * FROM evidence_for_parameter;                       -- each assumption, with its evidence
    SELECT * FROM evidence_gap;                                 -- what to fix first
    SELECT * FROM check_result WHERE kind <> 'recalculation';   -- theory, chance and changed assumptions
    SELECT * FROM scenario;                                     -- what the evidence does to the AI gain

## What it shows
**Experiments (52).** All were rerun on 24 December 2026, including those needing the regenerated V4 history, and match the stored results.

| Rests on | Count |
|---|---|
| Known mathematics, applied to fictional inputs | 13 |
| Assumptions with no external support | 31 |
| An AI time assumption that evidence contradicts | 8 |

**Assumptions (23 groups).** None is fully sourced.

| Status | Count |
|---|---|
| Contradicted by evidence (one was corrected in v2) | 8 |
| Mixed evidence | 2 |
| Shape supported, value assumed | 3 |
| Assumed | 10 |

**Math checks (52).** All 40 recalculations and theory checks agree with the published numbers. Two of four chance comparisons cannot be told apart from chance (weeks 5 and 49). All eight changed-assumption tests move the result substantially.

Ten experiments (weeks 7, 10, 12, 14, 19, 20, 25, 29, 32 and 43) were reproduced with their original code but have no separate check yet.

## Known studies behind each model
Every one of the 61 equations (9 core, 52 experiments) is matched to at least one published study in `study_map`. Run `SELECT * FROM known_studies WHERE week = 20;`.

| How the study relates | Links |
|---|---|
| Uses the same established method | 27 |
| Established idea, simplified here | 10 |
| Real-world evidence points the same way | 14 |
| Real-world evidence conflicts | 18 |
| Related, but asks a different question | 7 |

- **25 experiments use an established method as published.** That supports the calculation, not the assumed inputs or any claim about people.
- **Evidence conflicts with 4 core equations** (personal value, health, cash and time saved) **and 11 experiments** (weeks 1, 2, 10, 13, 18, 20, 45, 49, 50, 51 and 52).
- **No study was found for the freedom formula.**

### Source quality
| Type | References (59) |
|---|---|
| Peer-reviewed | 40 |
| Textbook or reference work | 7 |
| Official or institutional research | 6 |
| Preprint | 3 |
| Institutional working paper | 2 |
| Company page (a published price) | 1 |

- **Every citation was matched to a search result.** That confirms the work exists, not that the full paper was read. References that could not be confirmed were replaced or removed.
- **Three links were added from memory and not opened:** M01 (Keeney and Raiffa), M16 (Brier) and M22 (Markowitz). Open them during review.
- **The build now fails** if a citation is unconfirmed, a link goes to an encyclopedia, press, blog or personal site, a preprint is rated above Low, or anything that is not peer-reviewed is rated High.
- **The finding that matters most, extra work instead of free time, rests on two working papers and one preprint.** Treat it as provisional.

A match is not an endorsement. None of these authors has reviewed this project.

## The assumption that matters most
The models turn time saved at work into time for learning, people and rest. US time diaries link AI exposure to *longer* work hours, and a Danish study found no change in recorded hours. A Korean survey found saved time was mostly taken as leisure on the job.

| Adaptive gain over Human-led, points out of 100 (v2 + privacy) | Original 1,000 | US 10,000 |
|---|---|---|
| All saved work time becomes personal time | -0.14 | +0.27 |
| Half goes back to work | -0.35 | +0.00 |
| All goes back to work | -0.55 | -0.30 |
| US only: flat $20 monthly fee | | +0.30 |
| US only: flat fee, and all goes back to work | | -0.28 |
| Four times the normal fee (48.5% ahead) | -0.38 | |

In both subscription scenarios, a person pays $20 once per month with any AI choice, including a subsequent outage, and zero otherwise. The choice rule still assigns $5 per activity when comparing modes and checking cash. This isolates billing and leaves joint subscription optimization untested. The US scenarios use one seed (2034). The earlier per-activity billing gave Adaptive +0.3946 and AI-Enabled +0.1248. The corrected figures are +0.2998 and −0.0229.

These scenarios do not count any benefit of the extra work, such as higher pay or better output. The Danish study found no effect on earnings.

## How evidence was handled
- Evidence that contradicts the model is recorded alongside evidence that supports it.
- `verdict` separates support for the *shape* of an equation from support for its *value*. The v2 time target uses a survey benchmark. Its denominator and the effect of outages differ from the survey measure.
- `read_level` says what was read. **Most entries rest on abstracts or summaries, not full papers**, and some are working papers or preprints. A reviewer should confirm each one.
- `search_done = no` means no one has looked yet, not that no evidence exists.
- The search was targeted, not a systematic review.

## Rebuild
    python publication_verify.py                 # restores the V5 inputs
    python science-evidence/scenarios.py         # about 40 seconds; only if models change
    python science-evidence/build.py             # build and test
    python science-evidence/build.py --check     # confirm the committed file is current

Edit the tables in `data/`, never the database. The build fails if an experiment lacks an equation, assumption, result or claim, if an evidence status has no evidence behind it, or if the math disagrees with a published number.

## Next
1. Confirm the 19 sources against the full papers.
2. Search for evidence on the 10 assumed groups, starting with setup and checking time.
3. Change the models: saved work time, flat fees, the effect of connection on health, spending after 67 and income shocks.
4. Add separate checks for the remaining 10 experiments.
