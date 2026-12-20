# References and attribution

[← Back to README](../README.md)

**No third-party documents, datasets or software are copied into this repository.** Please obtain them from their sources.

## Data
- National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF). Nigeria Multiple Indicator Cluster Survey 2021 (MICS6), with the National Immunization Coverage Survey (NICS) supplement. Microdata reference NGA_2021_MICS_v01_M.
  - Available on request from the UNICEF MICS programme: https://mics.unicef.org
  - Catalogue entry: https://catalog.ihsn.org/catalog/11598
- Data citation format requested by the catalogue:
  > United Nations Children's Fund (UNICEF). Nigeria - Multiple Indicator Cluster Survey 2021, Round 6 (MICS 2021). Ref: NGA_2021_MICS_v01_M. Downloaded from [uri] on [date].

## Survey report
- National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF). August, 2022. *Multiple Indicator Cluster Survey 2021, Survey Findings Report.* Abuja, Nigeria: National Bureau of Statistics and United Nations Children's Fund.

Published values copied into the benchmark scripts (`src/analysis/13_tc11_benchmark.py`, `14_build_tc11_workbook.py`, `16_phase5_cohort_24_35.py`) come from Table TC.1.1, "Vaccinations in the first years of life", report page 172 (PDF page 187) of this report.

## Methods and software
- World Health Organization. *Vaccination Coverage Cluster Surveys: Reference Manual* (WHO/IVB/18.09). Geneva: WHO, 2018.
- World Health Organization / Biostat Global Consulting. *Vaccination Coverage Quality Indicators (VCQI)*: user guides, indicator list and forms-and-variables documentation (Stata and R versions).
- Biostat Global Consulting. Open-source code repositories (MIT-licensed where stated by the repository):
  - `mics2vcqi`: https://github.com/BiostatGlobalConsulting/mics2vcqi
  - `vcqi-stata-public`: https://github.com/BiostatGlobalConsulting/vcqi-stata-public
  - `vcqiR`: https://github.com/BiostatGlobalConsulting/vcqiR

## Disclaimer
The original collector of the data, the authorised distributor and the relevant funding agencies bear no responsibility for the use of the data or for interpretations or inferences based on such uses.
