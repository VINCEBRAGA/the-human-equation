# Seven choices and the effect of changing one answer

**Draft · Structural check only**

Every pair appears together once in the revision. The number of paths with a tied lead stays at 1,200 of 2,187. One edit can still replace every candidate for the lead. The results give no basis to promise a more stable individual reading.

## What changed

For the new job, Meaning replaces Wellbeing. At the weekend event, Wellbeing replaces Meaning, and the Money answer is reworded. The original repeated Freedom with Wellbeing and Contribution with Meaning. It omitted Freedom with Meaning and Wellbeing with Contribution. Each dimension still appears three times.

| Choices in A, B, C order | Original | Revision |
|---|---:|---:|
| Q1 | Connection, Money, Growth | Growth, Money, Connection |
| Q2 | Freedom, Wellbeing, Money | Meaning, Freedom, Money |
| Q3 | Contribution, Growth, Freedom | Contribution, Growth, Freedom |
| Q4 | Wellbeing, Meaning, Growth | Wellbeing, Meaning, Growth |
| Q5 | Meaning, Connection, Contribution | Connection, Contribution, Meaning |
| Q6 | Money, Contribution, Meaning | Money, Wellbeing, Contribution |
| Q7 | Connection, Freedom, Wellbeing | Freedom, Connection, Wellbeing |

| Coverage | Original | Revision |
|---|---:|---:|
| Distinct pairs offered together | 19 | 21 |
| Dimensions offered once in each letter position | 5 | 7 |
| Reachable solo leads | 7 | 7 |
| Reachable blends | 21 | 21 |
| Reachable lead and companion orders | 42 | 42 |

The revised A, B and C columns each contain every dimension once. Repeating any single letter now gives a seven-way tie. Balanced placement does not establish equivalent wording, difficulty or appeal. Actual position effects remain untested.

## How often the answers leave a choice open

Each of the 3⁷ possible answer strings counts once. Give one point per answer. Keep every highest-scoring dimension as a possible lead. Set aside that lead and keep every remaining maximum as a possible companion. Choosing among ties adds no points.

| Possible leads × companions per lead | Original | Revision |
|---|---:|---:|
| 1 × 1 | 324 | 336 |
| 1 × 2 | 27 | 21 |
| 1 × 4 | 204 | 210 |
| 1 × 5 | 432 | 420 |
| 2 × 1 | 924 | 924 |
| 3 × 2 | 252 | 252 |
| 7 × 6 | 24 | 24 |

| Paths and result states | Original | Revision |
|---|---:|---:|
| Paths with a lead tie | 1,200 | 1,200 |
| Paths with a companion tie | 939 | 927 |
| Pending states after selecting a lead | 1,587 | 1,575 |
| Resolved states with both selections | 7,722 | 7,686 |
| Total result states | 9,309 | 9,261 |

The two tie counts overlap on 276 paths in each design, including all three-way and seven-way lead ties. A pending state counts once per path and eligible lead when several companions remain. A resolved state counts each path and ordered pair once. For example, a seven-way tie has seven pending and 42 resolved states. These are possible outputs of the scoring rules. This script does not exercise the interface.

As a regression check, the answer string `BCAAAAA` retains Money as the sole lead with three points. Connection is one of four tied companions.

| Paths with a sole lead | Original | Revision |
|---|---:|---:|
| Connection | 141 | 141 |
| Money | 141 | 141 |
| Freedom | 140 | 141 |
| Growth | 145 | 141 |
| Wellbeing | 140 | 141 |
| Contribution | 140 | 141 |
| Meaning | 140 | 141 |

| Paths allowing each blend in either order | Original | Revision |
|---|---:|---:|
| Connection + Money | 262 | 262 |
| Connection + Freedom | 262 | 262 |
| Connection + Growth | 264 | 262 |
| Connection + Wellbeing | 262 | 262 |
| Connection + Contribution | 262 | 262 |
| Connection + Meaning | 262 | 262 |
| Money + Freedom | 262 | 262 |
| Money + Growth | 264 | 262 |
| Money + Wellbeing | 262 | 262 |
| Money + Contribution | 262 | 262 |
| Money + Meaning | 262 | 262 |
| Freedom + Growth | 267 | 262 |
| Freedom + Wellbeing | 210 | 262 |
| Freedom + Contribution | 266 | 262 |
| Freedom + Meaning | 316 | 262 |
| Growth + Wellbeing | 267 | 262 |
| Growth + Contribution | 267 | 262 |
| Growth + Meaning | 267 | 262 |
| Wellbeing + Contribution | 316 | 262 |
| Wellbeing + Meaning | 266 | 262 |
| Contribution + Meaning | 210 | 262 |

A path can allow several blends. Each pair counts once on that path even when either member can lead.

## Changing one answer

For each string, replace one letter with either alternative at each of seven positions. Count each comparison once in either direction, giving 2,187 × 7 × 2 ÷ 2 = 15,309 comparisons. A set can change while keeping at least one option. Disjoint sets share no option, so the result must change regardless of tie choices.

| Single-answer comparisons | Original | Revision |
|---|---:|---:|
| Different sets of eligible leads | 10,725 (70.1%) | 10,605 (69.3%) |
| No common lead | 849 (5.5%) | 861 (5.6%) |
| Different sets of eligible blends | 12,069 (78.8%) | 11,991 (78.3%) |
| No common blend | 2,040 (13.3%) | 2,100 (13.7%) |

The revision has fewer set changes overall but more cases with no common option. The counts weight every path and edit equally. They do not estimate visitor frequencies, test–retest reliability, motives or predictive validity. Changing which alternative appears in a question also changes what its letter means. Do not treat matching letter strings as repeated observations of a person.

## Reproduction

From the repository root, run `python3 research/profile-integrity-v2/sensitivity.py` to verify this report. Use `--write` to regenerate it. The script reads the current question and card arrays and uses a frozen original matrix from `fcc8ff4`. For an additional original-file check, pass `--baseline PATH` to a byte-for-byte copy of that revision’s `beta/profile.js`.

Original file SHA-256 `d3aac25a527b33187d894a5105952e76fb842aaf65d2c68b0815be50633321e3`.
