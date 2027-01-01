# Mandatory release gates

- Scope: approved issue, baseline, bounded diff, rollback plan and independent review.
- Research: frozen inputs, checksums, reproducibility, matched comparisons, uncertainty and independent scientific review for empirical claims. Synthetic outputs must remain labeled.
- Product: regression, Chromium/Firefox/WebKit, mobile, accessibility, performance and negative-case evidence on release SHA.
- Security/privacy: input handling, dependencies, least privilege, consent, deletion, private participant storage and qualified review.
- Deployment: isolated routes, same-revision CI, rollback rehearsal and final approval by Vincent Braga. No automatic production promotion.
- Commercial: customer evidence, pricing hypotheses tested, support, legal/IP and privacy review; no consequential ranking or unsupported predictions.

Record each gate as pass/fail/not run with evidence, reviewer and date. Missing evidence blocks the applicable release. A feasibility pilot is not validation. Governance-only PRs require scope verification and documentation review; they do not authorize product deployment.
