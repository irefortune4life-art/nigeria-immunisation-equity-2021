# Power BI dashboard

[← Back to README](../README.md) · [Page-by-page guide](page_guide.md) · [User guide](../docs/07_dashboard_user_guide.md)

## Overview
A seven-page Power BI report built on a star-schema data model:
- **lookup tables:** indicators, domains (national, zone, area, wealth, education, state) and analysis types;
- **fact tables:** estimates, vaccination-pathway categories, statistical comparisons and unknown-status counts.

## Design principles
- **No statistics are computed in Power BI.** Every estimate, interval and test result was produced and validated beforehand. The dashboard only displays them.
- **No accidental totals.** Automatic summarisation is switched off. Display measures show a value only when exactly one estimate is selected.
- **Uncertainty is always visible:** 95% confidence intervals as error bars and labels; caution colouring backed by text.
- **Denominators are explicit.** Dropout is always shown against Penta1 recipients.
- **No state rankings.** States appear alphabetically, with precision and weight-concentration warnings.
- **Significance only from adjusted tests.** "NOT ROBUST" results are labelled as not confirmed.
- **Historical notice on every page:** the data are from 2021 and are not current coverage.

## Pages
| # | Page | Purpose |
|---|---|---|
| 1 | Executive Overview | National headline indicators and the vaccination pathway |
| 2 | National Immunisation Coverage | Every antigen, by age group, compared with the published survey table |
| 3 | Zero-Dose and Dropout | Zero-dose with sensitivity analyses; dropout with its own denominator |
| 4 | Geographical Equity | Zones (with adjusted pairwise tests), urban/rural, all 37 states |
| 5 | Socioeconomic Equity | Wealth and education gradients; equity-gap tests |
| 6 | Methods, Data Quality and Limitations | Methods and interpretation in plain language |
| 7 | State Profile | One state at a time, with sample and precision details |

Details of every page: [page_guide.md](page_guide.md).

## Screenshots and interactive version
- **Status:** these are **not yet included**. The pages display derived estimates from the survey, and permission to publish derived results is awaiting the data provider's written clarification.
- **When cleared:** screenshots of all seven actual pages, and, if technically and legally possible, an interactive version, will be added here.

## Quality assurance
Every displayed value was reconciled automatically against the validated outputs. A final report-wide QA found no failures. See [quality assurance](../docs/08_quality_assurance.md).
