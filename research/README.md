# Reproduce the educational beta

All data are fictional. The model compares conditional scenarios. See the [scientific review and decision procedure](review/README.md) and the [current 52 review states](experiment_register.csv).

Run from the repository root in a clean checkout with Python 3.12.

```bash
python -m pip install -r research/environment.txt
python publication_verify.py
python research/verify_build.py
```

The first command installs the reference package versions. The publication check validates the distribution and restores V5. The build test starts without a derived index, consolidated table or HTML and compares the rebuilt artifacts to the snapshot. The two input manifests cover the index build, while SHA256SUMS covers the repository distribution.

## Rerun the eight model batches

Extract the [frozen history ZIP](https://github.com/VINCEBRAGA/the-human-equation/releases/download/v1.0.0-beta/THE-06-full-history-release.zip) at the repository root. Verify the database SHA-256 against `3e13b1f27ca53f4dfad857856fb125336192fc0921acb47866a6ba18a290ea96`. Alternatively run the V4 generator in a disposable checkout. Regeneration may change the physical SQLite bytes.

```bash
python research/reproduce.py
python research/validity/run.py
python research/robustness.py
python research/stress/run.py
python research/combined/run.py
python research/population/run.py
```

The first script reruns eight jobs with prior outputs removed in a temporary copy. It exits with an error on missing or differing results. The remaining scripts refresh supplementary outputs in place. The four-mode V4 history and the five-policy integrated model are distinct. Read the [model specification](../MODEL.md).

## Build after changing inputs

Run `python human-equation-release/build_release.py` followed by `python dashboard/build.py` in a working copy. This rewrites derived tables and drafts. Edit editorial/review.csv as the source of draft copy. Review changes before regenerating distribution checksums. Counts in metrics include historical rows. Filter current_batch for the current comparisons. Latest does not imply reviewed or validated.

The register tracks the latest educational scope. The earlier release remains the source for historical wording. The static audit summary and reproduction results supplied with v1.0 describe those earlier checks.
