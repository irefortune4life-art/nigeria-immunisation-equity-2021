# 8. Quality assurance

[← Back to README](../README.md)

## Data integrity
- All eight survey data files were audited against the official metadata: names, labels, record counts and unique identifiers.
- Checksums of the original files were recorded and re-verified at every stage. No record was changed or deleted.

## Validation before analysis
- **Benchmark reproduction:** the pre-declared coding specification reproduces all the required indicators of the survey's published national immunisation table (children 12–23 months), and most of its other cells, within 0.1 percentage point.
  - Each cell outside that tolerance was investigated and documented.
  - Most differences are explained by historical data-conversion rules. Those rules were run only as a replication check; the primary specification was not changed.
  - One difference reflects an internal inconsistency in the published report, and one remains unexplained.
- **Weights:** the child weight and the combined MICS + NICS sample reproduce the published denominators.
- **Standard errors:** the variance method reproduces the survey's published standard errors, nationally, for urban/rural areas, zones and states.

## Statistical safeguards
- Design-based confidence intervals for every estimate.
- Formal tests with Holm adjustment. A methodological review added full multiplicity families and removed one conclusion that had been based on overlapping intervals.
- Suppression, precision flags and weight-concentration warnings.

## Dashboard QA
- Every displayed estimate, interval, sample size and test result was reconciled automatically against the validated outputs, page by page.
- Each page was also reviewed on screen.
- A final report-wide QA checked:
  - lock integrity;
  - file validity;
  - no automatic aggregation;
  - required notices on every page;
  - cross-page consistency;
  - data, model and privacy safeguards.
- The approved dashboard and its data model are locked with a checksum manifest.

## What QA could not cover
- The dashboard was tested in Power BI Desktop only. It has not been tested in the Power BI Service or at other screen sizes.
- At state level, only Penta3 standard errors could be benchmarked against published values. Other state intervals use the same validated method without an external benchmark.
