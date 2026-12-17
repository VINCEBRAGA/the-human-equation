# Repository audit — 2026-12-17

Baseline main: e6a280c2e22ebf5958ad4bd3962cee27c09db10d. Prior audit reviewed metadata, changed-file inventories and selected source, not full execution or penetration testing.

| PR | Finding | Recommendation |
|---|---|---|
| #16 | Clean mergeable; research-beta route | Fresh CI and route checks |
| #10 | Conflicting; four research corrections | Reapply against main and independently reproduce |
| #8 | Conflicting draft; 106 assumptions | Resolve unknowns and reconcile workflows |
| #9 | Conflicting draft; conceptual framework | Reconcile with #8 and review claims |
| #11 | Mergeable draft behind main | Archive with provenance caveats |
| #13 | Conflicting, superseded by #16 | Compare unique changes before closure |
| #1 | Conflicting original staging | Reconcile remaining blockers, do not merge wholesale |

Beta 08: 4.47 MB HTML, dynamic rendering and external evidence retrieval require performance, security and accessibility review. HE11 branch seven commits ahead at audit; Chromium workflow 49811155842 passed 60 checks; not integrated or scientifically validated. Participant CSVs inspected were empty templates. No independent empirical approval for 52 experiments.

Sources: [PRs](https://github.com/vincebraga/the-human-equation/pulls), [HE11 run](https://github.com/vincebraga/the-human-equation/actions/runs/49811155842), MODEL.md, SCIENTIFIC-LIMITATIONS.md. Recheck live status before action.
