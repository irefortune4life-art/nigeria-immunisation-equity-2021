# 3. Data sources and permissions

[← Back to README](../README.md)

## Primary data
**Nigeria Multiple Indicator Cluster Survey 2021 (MICS6) with the National Immunization Coverage Survey (NICS) supplement.**
- National Bureau of Statistics (NBS), with support from UNICEF; distributed through the UNICEF Global MICS Programme.
- Catalogue reference: NGA_2021_MICS_v01_M.

The analysis uses the under-five (child) file and the survey design variables: strata, clusters and child sample weights.

## Access conditions (summary of the dataset's own terms)
The survey datasets are made available for legitimate research on condition of:
- a description of the research objectives;
- no use of the data for other purposes;
- **no redistribution or sharing of the data in any form**;
- citation of the data in all reports and publications;
- electronic copies of all reports and publications based on the data being sent to the data producers.

**Consequences for this repository:**
- **No microdata or record-level data are included,** and none ever will be.
- To reproduce the analysis, request the data yourself from https://mics.unicef.org.

## Derived results
- **Guidance received:** the published terms do not say explicitly whether derived outputs may appear in an online portfolio, so written clarification was requested. In December 2026 the UNICEF MICS programme confirmed in writing that publishing aggregate estimates derived from the microdata, including in a public portfolio, GitHub repository, interactive dashboard or social media, is consistent with the intended use of MICS data.
- **Conditions:** the terms of use must be respected and the microdata must not be redistributed.
- **Not an endorsement:** the guidance concerns data use. It is not a review or approval of this analysis, which is not an official NBS or UNICEF product.

**How the recommended safeguards are applied here:**

| Recommendation | In this repository |
|---|---|
| Suppress estimates based on fewer than 25 unweighted observations | Suppressed in all tables and in the dashboard |
| Flag estimates based on 25–49 unweighted observations | Flagged. One published estimate falls in this range: dropout in Sokoto |
| Confidence intervals account for the complex survey design | Yes; see [methodology](04_methodology.md) |
| No disclosure of individual-level information | Aggregates only. Very small unknown-status counts, exact state dropout sample sizes and cluster-level details are left out of the tables |

**Published here:** [findings and aggregate tables](../results/README.md) and [dashboard screenshots](../dashboard/README.md). The interactive dashboard file is not included.

## Secondary sources (cited, not redistributed)
- NBS & UNICEF (2022), *Multiple Indicator Cluster Survey 2021, Survey Findings Report*. Published benchmark tables and methods.
- WHO Vaccination Coverage Quality Indicators (VCQI) documentation, and the open-source `mics2vcqi` and VCQI code by Biostat Global Consulting. Coding conventions and cross-checks.

See [references](../references/README.md).

## Disclaimer
The original collector of the data, the authorised distributor and the funding agencies bear no responsibility for this analysis or for interpretations based on it.
