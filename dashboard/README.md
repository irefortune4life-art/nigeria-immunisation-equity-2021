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

## Quality assurance
Every displayed value was reconciled automatically against the validated outputs. A final report-wide QA found no failures. See [quality assurance](../docs/08_quality_assurance.md).

## Screenshots
These are the seven actual dashboard pages, exported from Power BI. Open an image to see it at full size.
- **2021 data:** the results are not current coverage.
- **Independent analysis:** this is not an official NBS or UNICEF product.
- **Document names on page 6:** these refer to internal project files. The public equivalents are in [docs/](../docs/04_methodology.md).
- **Interactive version:** not included.

### Page 1: Executive Overview
![Page 1: Executive Overview. National headline indicators with 95% confidence intervals, a chart of five vaccines and the vaccination pathway table](screenshots/page1_executive_overview.png)

### Page 2: National Immunisation Coverage
![Page 2: National Immunisation Coverage. Coverage of every antigen by age group, with a table comparing each estimate with the published survey value](screenshots/page2_national_coverage.png)

### Page 3: Zero-Dose and Dropout
![Page 3: Zero-Dose and Dropout. Zero-dose and dropout estimates with their sensitivity analyses, denominators and definitions](screenshots/page3_zero_dose_and_dropout.png)

### Page 4: Geographical Equity (zero-dose selected)
![Page 4: Geographical Equity (zero-dose selected). Zero-dose by geopolitical zone, by urban and rural residence, and for all states in alphabetical order](screenshots/page4_geographical_equity.png)

### Page 5: Socioeconomic Equity (zero-dose selected)
![Page 5: Socioeconomic Equity (zero-dose selected). Zero-dose by household wealth quintile and by mother's or caretaker's education, with tests of the gaps](screenshots/page5_socioeconomic_equity.png)

### Page 6: Methods, Data Quality and Limitations
![Page 6: Methods, Data Quality and Limitations. Text sections on methods, definitions, data quality and limitations](screenshots/page6_methods_and_limitations.png)

### Page 7: State Profile (Abia, the first state alphabetically)
![Page 7: State Profile (Abia, the first state alphabetically). Five immunisation indicators for Abia State with confidence intervals and precision warnings](screenshots/page7_state_profile_abia.png)

**Source:** Nigeria MICS6/NICS 2021 (NBS and UNICEF); analysis by Fortune Ireotoi. See [references](../references/README.md).
