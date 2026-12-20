# Source code

[← Back to README](../README.md) · [Reproducibility](../docs/10_reproducibility.md)

This is the code written for this project.
- **Data:** it needs the Nigeria MICS6/NICS 2021 microdata, which are **not included**; request them from https://mics.unicef.org.
- **Usage:** each script states its usage in its opening comment and takes its input/output folders as arguments. Run with `python -I`.
- **Withheld:** some dashboard page-building and validation scripts, whose text contains derived results awaiting publication permission.
- **Published values in the code:** `analysis/13_tc11_benchmark.py`, `analysis/14_build_tc11_workbook.py` and `analysis/16_phase5_cohort_24_35.py` contain values **copied from the published survey report** for benchmarking: the TC.1.1 percentages (12–23 and 24–35 months; vaccination records, mother's report, either) and the table's "Number of children" row. They are reproduced from, and must be cited as: National Bureau of Statistics (NBS) and United Nations Children's Fund (UNICEF). August, 2022. *Multiple Indicator Cluster Survey 2021, Survey Findings Report.* Abuja, Nigeria: National Bureau of Statistics and United Nations Children's Fund. Table TC.1.1, "Vaccinations in the first years of life", report page 172 (PDF page 187). They are not results of this project.

## `analysis/`: data intake, benchmarking, validation and equity analysis

| Script | Purpose (from the script's own description) |
|---|---|
| `01_extract_mics_dictionary.py` | Extract the variable-level data dictionary for Nigeria MICS 2021 from the |
| `02_profile_who_files.py` | Profile downloaded WHO immunisation workbooks (read-only) |
| `03_who_key_checks.py` | Targeted read-only checks on WHO workbooks: logical-key duplicates, the |
| `04_build_spreadsheets.py` | Build DATASET_INVENTORY.xlsx and IMMUNISATION_VARIABLE_MAPPING.xlsx from |
| `05_extract_pdf_text.py` | Extract text from a PDF page by page (read-only) into a text file with |
| `06_extract_mics_zip.py` | Extract the nested MICS SPSS zip into a separate working folder |
| `07_audit_ch.py` | Read-only structural audit of ch.sav against the IHSN metadata |
| `08_structural_audit.py` | Phase 3 read-only structural audit of every MICS .sav file |
| `09_child_design_audit.py` | Phase 3 read-only audit: child file, survey design and weight variables |
| `10_immunisation_codes_audit.py` | Phase 3 read-only audit of immunisation-module codes and skip patterns in ch.sav |
| `11_linkage_audit.py` | Phase 3 read-only file-linkage audit. Builds key-only joins in memory to count |
| `13_tc11_benchmark.py` | reproduce Table TC.1.1 (children 12-23 months, crude columns) from ch.sav. Contains the published TC.1.1 values (see the citation above) |
| `14_build_tc11_workbook.py` | Build MICS_TC11_BENCHMARK_RESULTS.xlsx from outputs/phase4 (aggregates only) |
| `15_dx_historical_code_check.py` | Phase 4 follow-up: emulate the EXACT historical mics2vcqi rules behind DX1 and DX2 |
| `16_phase5_cohort_24_35.py` | validate the 24-35-month cohort against TC.1.1 (right half, crude columns). Contains the published TC.1.1 values (see the citation above) |
| `16b_phase5_24_35_hx_replication.py` | Phase 5 Part B, SEPARATE replication sensitivity (Option A): 24-35 m cohort under the exact historical |
| `17b_phase5_weight_concentration.py` | Phase 5 Part C diagnostic: within-state weight concentration (aggregates only) |
| `17c_phase5_melevel_reconcile.py` | Phase 5 Part D: reconcile Phase 3's 334 melevel/welevel disagreements (HL14 link) with the UF4 link |
| `18_phase5_variance_validation.py` | Phase 5 Part E: validate the design-based variance method against the report's sampling-error tables |
| `19_phase6_descriptive_equity.py` | descriptive equity analysis, children 12-23 months (MICS-NICS 2021, combined sample) |
| `19a_phase6_penta3_without_penta1.py` | Phase 6 diagnostic: children with Penta3 evidence but no Penta1 evidence under the original specification |
| `19b_phase6_tables.py` | render markdown tables from the Phase 6 aggregate CSVs (no hand-typed figures) |
| `20_phase6_formal_estimates.py` | Phase 6 (formal execution order): descriptive immunisation equity estimates, Nigeria MICS-NICS 2021 |
| `20c_phase6_md_tables.py` | render markdown tables for the Phase 6 reports from the formal aggregate CSVs (no hand-typed figures) |
| `21_phase6_multiplicity_check.py` | Phase 6 clarification: multiple-comparison audit of the Phase 6 design-based tests |

## `dashboard/`: dashboard data preparation, model checks and QA (published subset)

| Script | Purpose (from the script's own description) |
|---|---|
| `22a_phase7_national_antigen_estimates.py` | Phase 7 Stage 2 (decision D1): national design-based SEs and 95% CIs for the TC.1.1 antigens and composite |
| `22b_phase7_data_dictionary.py` | generate PHASE7_DATA_DICTIONARY.md from the column definitions below and the actual tables |
| `23b_phase7_validate_model_offline.ps1` | offline validation of model.bim using Power BI Desktop's own Tabular Object Model library |
| `23c_phase7_live_model_query.ps1` | LIVE validation, step 1 of 2. Run only while NigeriaImmunisationEquity.pbip is open in Power BI Desktop |
| `24b_phase7_live_dax_query.ps1` | run named DAX queries (from a JSON file: {"name": "EVALUATE ..."}) read-only against the model of the |
| `24c_phase7_apply_page1.py` | copy the validated Page 1 staging folder into the Power BI project |
| `25_phase7_build_page2.py` | generate Page 2 (National Immunisation Coverage) as PBIR files in a staging folder, schema-validated |
| `25c_phase7_apply_page.py` | copy ONE validated staged page folder into the Power BI project (generic; used from Page 2 on) |
| `25d_phase7_validate_page2.py` | validate Page 2 (National Coverage) |
| `30a_issue17_nics_cluster_reconciliation.py` | Issue #17 investigation (read-only): planned NICS/MICS clusters (report Table SD.2), final effective clusters (Table SD.3) |
| `31_phase7_full_qa.py` | report-wide dashboard QA (read-only). Consolidates the re-run page validations (stage5_qa/rerun_results) and adds |
| `p7_pbir.py` | Shared helpers for generating PBIR (Power BI enhanced report format) visual files and validating them against the |
