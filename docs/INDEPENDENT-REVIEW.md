# Independent review brief

Status on 24 December 2026: **neither review has been done.** Vincent Braga chose to launch the public beta without them. Automated checks and AI-assisted review do not count as independent review.

Site: https://vincebraga.github.io/the-human-equation/ · Dashboard: https://vincebraga.github.io/the-human-equation/research/

## Scientific review

Reviewer: someone with experience in simulation or quantitative social science who did not build the models.

Read first: [MODEL.md](../MODEL.md), [ASSUMPTIONS.md](../ASSUMPTIONS.md), [SCIENTIFIC-LIMITATIONS.md](../SCIENTIFIC-LIMITATIONS.md), [reproduction steps](../research/README.md).

1. Do `python publication_verify.py` and `python research/verify_build.py` pass on a clean copy?
2. Do the assumptions support the way each headline result is worded? Start with experiments 12, 19, 23, 31, 34, 47, 51 and 52.
3. Is it clear throughout that people and results are synthetic, not observed?
4. Could a visitor read any wording as a prediction, diagnosis or personal advice?
5. Which results should be reworded, qualified or removed?

## Accessibility review

Reviewer: an accessibility specialist, ideally with testing by disabled users. Target: WCAG 2.2 AA.

1. Complete Explore Life, the quiz, the weekly check-in and a saved summary using only a keyboard.
2. Repeat with VoiceOver on iPhone and Mac, and NVDA on Windows. Check the embedded quiz and announcements after each choice.
3. Check 200% and 400% zoom, large text settings, and contrast over the homepage photograph.
4. Check that charts have usable text alternatives, and that saved images have an equivalent. Only the summary offers a text copy today.
5. Check touch targets, form labels and error messages.

Automated evidence so far: axe-core 4.10.3 scans of WCAG 2.0 and 2.1 A/AA rules. These find only some problems.

## Record

| Review | Reviewer | Date | Version | Outcome | Follow-up |
|---|---|---|---|---|---|
| Scientific | Not assigned | | | Not started | |
| Accessibility | Not assigned | | | Not started | |
