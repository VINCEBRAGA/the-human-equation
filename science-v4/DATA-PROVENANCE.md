# Synthetic data provenance

The canonical `people.csv` and `relationships.csv` here are the original synthetic source CSV files for The Human Equation v1.0.0-beta. The population contains 1,000 fictional individuals. Do not append `batches/people-001.csv`: those 20 records overlap the full population.

`science-v4/build.py` reads these source CSVs and generates the larger `life.sqlite` simulation database. The original reference database has SHA-256 `3e13b1f27ca53f4dfad857856fb125336192fc0921acb47866a6ba18a290ea96`; its 121 MB size exceeds GitHub's 100 MiB per-file limit, so it is not committed to ordinary Git. Rebuilding and comparing the output hash requires the pinned original environment and verification; do not assume every rerun produces identical SQLite bytes.

These are modeled, fictional records, not real participants, empirical observations, causal findings, or predictions. See [scientific limitations](../SCIENTIFIC-LIMITATIONS.md) and [data license](../DATA-LICENSE.md).
