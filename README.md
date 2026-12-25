# Immunisation Equity, Zero-Dose Children and Geographical Disparities in Nigeria: A Data-Driven Analysis Using the 2021 MICS/NICS

**Author:** Fortune Ireotoi

*MICS/NICS: the Nigeria Multiple Indicator Cluster Survey / National Immunization Coverage Survey.*

> **Status:** analysis and Power BI dashboard complete (2026). This repository contains the project's **findings, dashboard screenshots, methods, code and documentation**.
>
> **No survey microdata are included.** Only aggregate estimates are published (see [Data access and permissions](#10-data-access-and-permissions)).
>
> **Independent analysis:** this is the author's own work, not an official product of the National Bureau of Statistics (NBS) or UNICEF.

**In 2021, about three in ten Nigerian children aged 12–23 months (29.7%; 95% CI 27.5–32.0) were zero-dose.** Among those who started the pentavalent series, 19.6% (17.8–21.4) did not receive the third dose. [See the findings](results/README.md).

[![Dashboard page 1, Executive Overview: Penta1 coverage 70.3%, Penta3 56.6%, MCV1 60.3%, zero-dose 29.7% and Penta1-to-Penta3 dropout 19.6%, with 95% confidence intervals](dashboard/screenshots/page1_executive_overview.png)](dashboard/README.md)

---

## Contents
1. [Executive summary](#1-executive-summary)
2. [Public-health background](#2-public-health-background)
3. [Problem statement](#3-problem-statement)
4. [Research objectives](#4-research-objectives)
5. [Research questions](#5-research-questions)
6. [Geographic scope](#6-geographic-scope)
7. [Study population](#7-study-population)
8. [Survey period](#8-survey-period)
9. [Data sources](#9-data-sources)
10. [Data access and permissions](#10-data-access-and-permissions)
11. [Methodology overview](#11-methodology-overview)
12. [Indicator definitions](#12-indicator-definitions)
13. [Analytical workflow](#13-analytical-workflow)
14. [Power BI dashboard](#14-power-bi-dashboard)
15. [Quality assurance](#15-quality-assurance)
16. [Findings](#16-findings)
17. [Limitations](#17-limitations)
18. [Reproducibility](#18-reproducibility)
19. [Software and tools](#19-software-and-tools)
20. [Repository structure](#20-repository-structure)
21. [References and attribution](#21-references-and-attribution)
22. [Citation](#22-citation)
23. [Project status](#23-project-status)

---

## 1. Executive summary
- **What the project does:** measures how far childhood immunisation in Nigeria reached children in **2021**, who was missed, and where. The focus is on **zero-dose children**: children who never received the first dose of the diphtheria-tetanus-pertussis-containing vaccine (pentavalent, "Penta1").
- **Data:** the nationally representative **Nigeria MICS6/NICS 2021** survey.
- **What it covers:**
  - coverage of every routine antigen;
  - zero-dose prevalence;
  - dropout between the first and third pentavalent doses;
  - how these differ by **geopolitical zone, state, urban/rural residence, household wealth and mother's/caretaker's education**.
- **Method:**
  - every estimate is **survey-weighted** with **design-based 95% confidence intervals**;
  - differences between groups are judged only by **formal statistical tests adjusted for multiple comparisons**.
- **Delivery:** a seven-page **Power BI dashboard** with built-in safeguards (no automatic totals, suppression of small samples, precision warnings, no state rankings).
- **Quality:**
  - the analysis reproduces the survey's own published national tables and sampling errors before any new estimate is made;
  - every displayed number was checked automatically against the validated outputs.

## 2. Public-health background
Routine childhood immunisation prevents measles, diphtheria, pertussis, polio and other serious diseases.

The global Immunization Agenda 2030 (IA2030) puts particular emphasis on **zero-dose children**. They often live in communities that are missed by other health services too, so reaching them is a key equity goal.

Reliable, sub-national evidence on which children are missed, and where, is therefore important for planning.

## 3. Problem statement
National coverage averages can hide large differences between regions and social groups. Programme managers need estimates that:
- describe coverage, zero-dose and dropout **by place and by socioeconomic group**;
- show **how precise** each estimate is, because survey estimates for small areas can be uncertain;
- distinguish **real, statistically supported differences** from differences that may be due to sampling;
- avoid misleading presentations, such as ranking states whose estimates overlap heavily.

## 4. Research objectives
1. Reproduce the published national immunisation estimates of the MICS/NICS 2021 survey from the microdata, to validate the analysis pipeline.
2. Estimate coverage, zero-dose prevalence and dropout with design-based uncertainty.
3. Describe geographical and socioeconomic inequalities, with formal multiplicity-adjusted tests.
4. Present the results in a transparent, decision-support Power BI dashboard.

## 5. Research questions
The project's initial analytical framework proposed five research questions. The completed work answers the first three. The remaining two were outside the scope of the completed analysis (see [Limitations](#17-limitations)).

1. **Magnitude:** what share of Nigerian children aged 12–23 months were zero-dose (no Penta1) or under-immunised in 2021, nationally and by zone and state?
2. **Equity:** how do zero-dose, coverage and dropout vary by household wealth, mother's/caretaker's education and urban/rural residence, and how large are the gaps?
3. **Geography:** how do zones and states differ, once sampling uncertainty is taken into account?

Proposed in the initial framework but **not carried out**:
- caregiver-reported reasons for non-vaccination;
- cross-country and trend comparisons;
- breakdowns by child sex and ethnicity;
- multivariable (adjusted) analysis.

## 6. Geographic scope
Nigeria: all **36 states and the Federal Capital Territory (FCT)**, grouped into **six geopolitical zones**. Results are produced for the national level, zones, urban/rural areas and states.

## 7. Study population
- **Main population:** children aged **12–23 months** with a completed under-5 interview.
- **Second age group:** children aged **24–35 months**, for indicators defined for older children: the second measles dose (MCV2) and "all antigens" full immunisation. Also used as a zero-dose sensitivity check.

## 8. Survey period
- **Fieldwork:** September to December 2021 (NBS & UNICEF, 2022, Survey Findings Report, section 2.7).
- **All results describe the 2021 survey period. They are not current coverage.**

## 9. Data sources
| Source | Use | Included here? |
|---|---|---|
| Nigeria MICS6/NICS 2021 microdata (National Bureau of Statistics with UNICEF; distributed through the UNICEF MICS programme) | All estimates | **No.** Redistribution is prohibited; see section 10 |
| MICS/NICS 2021 Survey Findings Report (NBS & UNICEF, 2022) | Methods, published benchmark tables | **No** (cited and linked) |
| WHO Vaccination Coverage Quality Indicators (VCQI) documentation and the open-source `mics2vcqi` / VCQI code (Biostat Global Consulting) | Coding rules, cross-checks | **No** (cited and linked) |

## 10. Data access and permissions
- **Microdata:** the MICS/NICS microdata are **not included and must not be redistributed**. The dataset's access conditions require:
  - registration;
  - use only for the stated research objectives;
  - **no redistribution or sharing of data in any form**;
  - citation of the data in all reports and publications;
  - electronic copies of reports and publications to the data producers.
- **Getting the data:** researchers can request the data themselves from the UNICEF MICS programme (https://mics.unicef.org).
- **Derived results:** in December 2026 the UNICEF MICS programme confirmed in writing that publishing aggregate estimates derived from the microdata, including in a public portfolio, GitHub repository, interactive dashboard or social media, is consistent with the intended use of MICS data, provided that the terms of use are respected and the microdata are not redistributed. This is guidance on data use, not an endorsement of the analysis.
- **Safeguards applied:** estimates from fewer than 25 children are suppressed, those from 25–49 children are flagged, and nothing here identifies an individual.

Details: [docs/03_data_sources_and_permissions.md](docs/03_data_sources_and_permissions.md).

## 11. Methodology overview
- **Survey design:** each estimate uses the survey weights, strata (states) and clusters, so it represents the population and its uncertainty is correct.
  - **Taylor linearisation** is a standard way of calculating standard errors for complex surveys.
  - Subgroups are analysed as *domains* within the full design, rather than by cutting the data apart.
- **Confidence intervals:** 95% intervals are computed on the logit scale, so they stay between 0% and 100%, with degrees of freedom based on the number of clusters.
- **Vaccination evidence:** a vaccination card (dates or ticks) **or** the mother's/caretaker's report, following a coding specification written *before* any results were calculated.
- **Comparisons:** design-based tests (Wald F tests for "are all groups equal?", t tests for pairs of groups), with **Holm adjustment** for multiple comparisons. Overlapping confidence intervals are **never** used as a test.
- **Safeguards:**
  - estimates from fewer than 25 children are suppressed, and those from 25–49 are flagged;
  - imprecise estimates are flagged;
  - states with unstable sampling weights carry warnings;
  - states are never ranked.

Details: [docs/04_methodology.md](docs/04_methodology.md).

## 12. Indicator definitions
| Indicator | Who is counted (denominator) | Definition |
|---|---|---|
| Antigen coverage (e.g. BCG, Penta1–3, PCV3, MCV1) | All children 12–23 months | Evidence of the dose on a card or in the caregiver's report |
| **Zero-dose** | All children 12–23 months | No evidence of Penta1. Children whose status is unknown ("don't know") are counted as not vaccinated |
| **Penta1-to-Penta3 dropout** | Children who **received Penta1** | Percentage of Penta1 recipients without Penta3 |
| Started but not completed | All children 12–23 months | Penta1 received, Penta3 not received |
| No recorded vaccinations | All children 12–23 months | No evidence of any routine antigen. **Not the same as zero-dose** |
| MCV2, all antigens | All children 24–35 months | Defined for the older age group |

All estimates are **survey-weighted percentages, not counts of children**.

Details: [docs/05_indicator_definitions.md](docs/05_indicator_definitions.md).

## 13. Analytical workflow
```
Data intake & integrity checks  →  Coding specification (pre-declared)  →  Reproduce published national tables
        →  Validate weights & standard errors  →  Equity analysis with design-based CIs and adjusted tests
        →  Aggregate tables for the dashboard  →  Power BI model & seven pages  →  Automated QA of every displayed value
```
Details: [docs/06_analytical_workflow.md](docs/06_analytical_workflow.md).

## 14. Power BI dashboard
The dashboard is the project's main output. It has seven pages:

| Page | Content |
|---|---|
| 1. Executive Overview | Headline indicators with 95% CIs, coverage chart, vaccination pathway |
| 2. National Immunisation Coverage | All antigens by age group, compared with the published survey table |
| 3. Zero-Dose and Dropout | Zero-dose, sensitivity analyses, dropout with its own denominator |
| 4. Geographical Equity | Zones (with adjusted tests), urban/rural, and all 37 states in alphabetical order |
| 5. Socioeconomic Equity | Wealth and education gradients and gap tests |
| 6. Methods, Data Quality and Limitations | How to read and use the results |
| 7. State Profile | One state at a time, with precision and sampling warnings |

See [dashboard/README.md](dashboard/README.md) and [dashboard/page_guide.md](dashboard/page_guide.md).

**Screenshots of all seven pages** are in [dashboard/README.md](dashboard/README.md). The interactive file is not included.

## 15. Quality assurance
- **Microdata integrity:** structural audit of all eight survey files against the official metadata; checksums verified at every stage; no record changed.
- **Benchmarking:** the pre-declared coding reproduces the published national table (TC.1.1) for the principal indicators; the remaining differences were each investigated and documented.
- **Variance:** the variance method reproduces the survey's published standard errors.
- **Dashboard:** every displayed estimate, interval and test result is reconciled automatically against the validated outputs. A final report-wide QA was run, and the approved dashboard is locked against change.

Details: [docs/08_quality_assurance.md](docs/08_quality_assurance.md).

## 16. Findings
Children aged 12–23 months, 2021. Estimates are survey-weighted, with 95% confidence intervals in brackets.

| National indicator | Estimate % (95% CI) |
|---|---|
| Penta1 coverage | 70.3 (68.0–72.5) |
| Penta3 coverage | 56.6 (54.2–58.9) |
| First measles dose (MCV1) coverage | 60.3 (58.1–62.5) |
| **Zero-dose** | **29.7 (27.5–32.0)** |
| **Penta1-to-Penta3 dropout**, among children who received Penta1 | **19.6 (17.8–21.4)** |

**Zero-dose was unevenly distributed:**

| Comparison | Zero-dose % | Difference, percentage points (95% CI) |
|---|---|---|
| No education vs higher education (mother or caretaker) | 50.5 vs 3.5 | 47.0 (43.2–50.7) |
| Poorest vs richest households | 48.5 vs 6.8 | 41.7 (36.7–46.7) |
| Rural vs urban | 37.5 vs 15.9 | 21.6 (17.3–25.9) |

- **Zones:** zero-dose was 44.5% in the North West and 41.3% in the North East. Both were significantly higher than in each of the other four zones.
- **Significance:** all the differences above remain significant after adjustment for multiple comparisons.
- **Interpretation:** these are associations, not causes. The education, wealth and residence gaps overlap and were not tested against each other.

**Full results:** [results/README.md](results/README.md), with zone, wealth, education and state tables and downloadable CSV files.

## 17. Limitations
- **Timing:** the data describe 2021, not current coverage.
- **Recall:** part of the evidence comes from caregiver recall, whose error cannot be measured.
- **Unknown status:** unknown status is counted as not vaccinated in the primary zero-dose definition; sensitivity analyses are provided.
- **State precision:** state estimates are imprecise, and four states have concentrated sampling weights.
- **Descriptive only:** results are associations, not causes. Wealth, education, residence and region overlap, and their independent effects were not estimated.
- **Not included:** see the not-done list in [section 5](#5-research-questions).

Details: [docs/09_limitations.md](docs/09_limitations.md).

## 18. Reproducibility
- **What's here:** all approved analysis code is in [`src/`](src/README.md).
- **What you need:** the MICS/NICS 2021 microdata, which you must request yourself from UNICEF MICS.
- **Scripts not included:** a small number of dashboard-building and validation scripts are not in this repository. See [reproducibility](docs/10_reproducibility.md).
- **Published benchmark values:** scripts `13`, `14` and `16` contain values copied from the survey report's Table TC.1.1 (NBS & UNICEF, 2022, report page 172), used only to check the analysis against the published figures. They are cited in [src/README.md](src/README.md).

Details: [docs/10_reproducibility.md](docs/10_reproducibility.md).

## 19. Software and tools
- **Python 3.15** with pandas, NumPy, SciPy, pyreadstat (SPSS file reading) and openpyxl ([requirements.txt](requirements.txt)).
- **Microsoft Power BI Desktop** (project format `.pbip`).
- **PowerShell** for read-only checks against the local Power BI model.

## 20. Repository structure
```
README.md                     this file
docs/                         background, methods, definitions, workflow, QA, limitations, reproducibility
results/                      findings, with aggregate tables as CSV files
dashboard/                    dashboard overview, screenshots and page-by-page guide
src/analysis/                 data intake, benchmarking, validation and equity-analysis code
src/dashboard/                dashboard data and QA code (subset; see src/README.md)
references/                   bibliography and links (no third-party documents copied)
requirements.txt              Python packages used
CITATION.cff                  how to cite this project
```

## 21. References and attribution
See [references/README.md](references/README.md).
- **Data:** National Bureau of Statistics (NBS) and UNICEF, Nigeria MICS6/NICS 2021.
- **Methods:** the WHO VCQI documentation and the open-source `mics2vcqi` / VCQI code by Biostat Global Consulting.
- **Disclaimer:** the data producers bear no responsibility for this analysis or its interpretations.

## 22. Citation
- **This project:** cite it as below. The details are also in [CITATION.cff](CITATION.cff), and GitHub shows them under "Cite this repository".

  > Ireotoi, F. *Immunisation Equity, Zero-Dose Children and Geographical Disparities in Nigeria: A Data-Driven Analysis Using the 2021 MICS/NICS* [Computer software]. https://github.com/irefortune4life-art/nigeria-immunisation-equity-2021
- **The survey report:**

  > National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF). August, 2022. *Multiple Indicator Cluster Survey 2021, Survey Findings Report.* Abuja, Nigeria: National Bureau of Statistics and United Nations Children's Fund.

## 23. Project status
| Component | Status |
|---|---|
| Analysis and validation | Complete |
| Power BI dashboard (seven pages) | Complete, quality-assured and locked |
| Methods, code and documentation | Published here |
| Findings, aggregate tables and dashboard screenshots | Published here |
| Interactive dashboard | Not yet published |
| Licence | Not yet chosen; until a licence is added, normal copyright applies |
