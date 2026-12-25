# 10. Reproducibility

[← Back to README](../README.md) · [Code index](../src/README.md)

## What you need
1. **The microdata.** Request the Nigeria MICS6/NICS 2021 datasets yourself from the UNICEF MICS programme (https://mics.unicef.org). They are **not** in this repository and must not be redistributed.
2. **Python 3.15** with the packages in [`requirements.txt`](../requirements.txt).
3. **Microsoft Power BI Desktop** (Windows), for the dashboard-related steps only.

## Running the analysis
- **Arguments:** each script takes its input and output folders as command-line arguments. There are no hard-coded personal paths. Each script's opening comment gives its usage.
- **Isolated mode:** run scripts with `python -I`, so that only the intended code runs.
- **Typical order:**
  1. **Data intake and audit:** `src/analysis/01`–`11`.
  2. **Benchmark against the published table:** `13`–`16b`. Script `13` also contains the vaccination-coding functions that the later scripts load.
  3. **Weight and standard-error validation:** `17b`, `17c`, `18`.
  4. **Equity estimates and tests:** `19`–`21`. Script `20_phase6_formal_estimates.py` produces the formal estimates; `21` re-checks the multiple-comparison adjustments.
  5. **Dashboard data and QA:** `src/dashboard/`.

## What is not included
- **Some scripts:** a small number of dashboard page builders and validators, which embed displayed figures, are not in this repository. They were held back before publication of derived results was cleared and have not been added since.
- **The interactive dashboard file and the full-precision outputs:** the validated aggregate results are published, rounded, in [results/](../results/README.md).
- **Published values in the benchmark scripts:** scripts `13`, `14` and `16` contain values copied from the published survey table, used only for comparison. Source: National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF). August, 2022. *Multiple Indicator Cluster Survey 2021, Survey Findings Report.* Abuja, Nigeria: National Bureau of Statistics and United Nations Children's Fund. Table TC.1.1, "Vaccinations in the first years of life", report page 172 (PDF page 187).
- **Consequence:** the dashboard itself cannot be rebuilt from this repository alone. The methods and data model are fully documented in [docs/07](07_dashboard_user_guide.md) and [dashboard/](../dashboard/README.md).

## Verifying your own run
The published survey report provides national benchmark tables and standard errors. A correct run reproduces the published national values for the principal indicators. Known, documented small differences are described in [quality assurance](08_quality_assurance.md).
