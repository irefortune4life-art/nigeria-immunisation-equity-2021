# 6. Analytical workflow

[← Back to README](../README.md)

The project ran in stages. Each stage had written specifications, validation checks and an approval before the next began.

| Stage | What was done | Main safeguard |
|---|---|---|
| 1. Scoping | Research questions, indicator list, data-source register | Agreed scope before data work |
| 2. Methods review | Survey methodology, WHO VCQI coding conventions, card/recall rules | Documented evidence for every rule |
| 3. Data intake | Microdata obtained, checksummed and audited against the official metadata; file linkage and survey-design variables checked | Original files never modified |
| 4. Benchmark | Coding specification written **before** calculation; published national table reproduced; discrepancies investigated with labelled diagnostics | Primary specification not tuned to fit published values |
| 5. Validation | Survey weights validated; published standard errors reproduced; zero-dose definition, state reporting policy and socioeconomic variables reviewed | Methods approved before equity analysis |
| 6. Equity analysis | Coverage, zero-dose and dropout with design-based CIs; Wald and pairwise tests with Holm adjustment | Multiplicity re-checked; CI-overlap reasoning removed |
| 7. Dashboard | Validated aggregate tables → Power BI model → seven pages, each validated against the source tables | No statistics computed in Power BI; locked after approval |

## Code map
- **Stages 3–6:** the scripts in [`src/analysis/`](../src/README.md).
- **Stage 7:** data, model and QA scripts in [`src/dashboard/`](../src/README.md). Some are not included; see [reproducibility](10_reproducibility.md).

## Principles applied throughout
- **Data handling:** read-only access to the original data, with checksums recorded; aggregate outputs only.
- **Pre-declared rules:** coding rules declared in advance; sensitivity analyses clearly labelled.
- **Statistics:** design-based estimates with uncertainty; significance only from adjusted tests.
- **Records:** every change to an approved output documented.
