"""Phase 7 Stage 2: generate PHASE7_DATA_DICTIONARY.md from the column definitions below and the actual tables.
Fails if any column in the tables is undocumented, or any documented column does not exist.
Usage: python -I 22b_phase7_data_dictionary.py <project_dir>
"""
import json
import os
import sys

import pandas as pd

proj = sys.argv[1]
P7 = os.path.join(proj, "outputs", "phase7", "powerbi")
TAB = os.path.join(P7, "tables")
man = json.load(open(os.path.join(P7, "p7_stage2_manifest.json")))

TABLE_DOC = {
    "DimIndicator": ("Dimension", "IndicatorID", "One row per indicator: names, age group, denominator, unit, definition and methods note. Written in script 22 from the approved Phase 4-6 definitions."),
    "DimDomain": ("Dimension", "DomainKey", "One row per reporting domain (national, zone, area, wealth quintile, mother's education, state). States carry their zone (for zone -> state drill-through) and the weight-concentration flag. Built from p6_estimates.csv labels and the Phase 5 state file."),
    "DimAnalysis": ("Dimension", "AnalysisID", "Primary vs sensitivity analyses, so sensitivity results are never mixed with primary results."),
    "FactEstimate": ("Fact", "EstimateKey", "Every estimate to display: one row per indicator x domain x analysis. Values copied exactly from the validated outputs (reconciled in script 22)."),
    "FactDTPCategory": ("Fact", "CategoryKey", "Mutually exclusive DTP categories (zero-dose / Penta1 without Penta3 / Penta1 and Penta3) per non-state domain; sum to 100%."),
    "FactComparison": ("Fact", "ComparisonKey", "Design-based statistical comparisons with Holm-adjusted p-values and conclusions (20 Wald tests, 15 two-group gaps, 75 zone pairs)."),
    "FactUnknownStatus": ("Fact", "UnknownKey", "National counts of children whose vaccination status could not be established (counted as not vaccinated)."),
}
COL = {
    "DimIndicator": {
        "IndicatorID": "Key. Short code (e.g. PENTA1, ZERODOSE, DROPOUT).",
        "IndicatorName": "Full display name.", "ShortName": "Short label for charts.",
        "IndicatorGroup": "Single antigen / Composite / No vaccination / Zero-dose and dropout / Comparison measure.",
        "DefaultAgeGroup": "Age group the indicator is defined for (12-23 or 24-35 months). FactEstimate.AgeGroup is authoritative per row.",
        "DenominatorDescription": "Who is in the denominator. Dropout = Penta1 recipients; all others = all children of the age group.",
        "Unit": "% (percentage of the denominator) or pp (percentage points).",
        "HigherIsBetter": "TRUE for coverage; FALSE for zero-dose, dropout, no vaccinations and the coverage gap. For colour semantics only.",
        "Definition": "Plain-English definition for tooltips.", "MethodsNote": "Qualification to show with the indicator (blank if none).",
        "SortOrder": "Display order.", "InPhase6EquityAnalysis": "TRUE for the five indicators with subgroup and state estimates (Phase 6)."},
    "DimDomain": {
        "DomainKey": "Key. NAT, ZONE_n, AREA_n, WEALTH_n, EDU_n, STATE_n (n = survey code).",
        "DimensionType": "National / Zone / Area / Wealth quintile / Mother's education / State.",
        "DimensionLabel": "Display name of the dimension.", "DimensionOrder": "Sort order of dimensions.",
        "DomainCode": "Survey code (zone, HH6, windex5, melevel, HH7).", "DomainLabel": "Display label.",
        "DomainSortOrder": "Sort order within dimension. States: survey code order = alphabetical, FCT last. Never sort states by value.",
        "ZoneKey": "For zones and states: the zone's DomainKey (states -> zone hierarchy).", "ZoneName": "Zone name for zones and states.",
        "IsSpecialWarningState": "TRUE for Ebonyi, Anambra, Imo, Enugu (weight-concentration warning).",
        "StateClustersMICS": "States only: MICS clusters in the state (Phase 5).", "StateClustersNICS": "States only: NICS clusters in the state (Phase 5).",
        "StateNICSShareOfWeight12to23Pct": "States only: % of the state's 12-23 m weight from NICS clusters (Phase 5).",
        "IsMissingCategory": "TRUE for mother's education 'Missing/DK (code 9)' (n = 2; always suppressed)."},
    "DimAnalysis": {
        "AnalysisID": "Key. PRIMARY, S1_UNKNOWN_EXCLUDED, S2_AGE_24_35, SENS_WHO_DROPOUT.", "AnalysisName": "Display name.",
        "AnalysisDescription": "What the analysis is.", "IsPrimary": "TRUE only for the primary analysis.", "SortOrder": "Display order."},
    "FactEstimate": {
        "EstimateKey": "Key = IndicatorID|DomainKey|AnalysisID.", "IndicatorID": "-> DimIndicator.", "DomainKey": "-> DimDomain.", "AnalysisID": "-> DimAnalysis.",
        "AgeGroup": "Age group of THIS row (12-23 or 24-35 months).",
        "DenominatorType": "Population in the denominator for this row. Dropout rows: Penta1 recipients; S1 rows: known Penta1 status; S2 rows: children 24-35 m.",
        "Unit": "% or pp.", "UnweightedN": "Unweighted number of children in the denominator. Blank for point-estimate-only comparison rows.",
        "WeightedDenominator": "Survey-weighted denominator (normalised weights; NOT a population count).",
        "WeightedNumerator": "Survey-weighted numerator (normalised; NOT a population count). Blank when suppressed.",
        "Estimate": "Point estimate on a 0-100 scale (% or pp). Blank when suppressed. Do not summarise.",
        "SE_pp": "Design-based (Taylor-linearised) standard error, percentage points.",
        "CI95_Lower": "95% CI lower bound (logit-transformed, t with design df). Primary interval to display.",
        "CI95_Upper": "95% CI upper bound (logit-transformed, t with design df).",
        "CI_Method": "How the CI was computed, or why there is none.",
        "CI_ReportStyle_Lower": "Estimate - 2SE (MICS report convention). Traceability only; do not display (can be < 0).",
        "CI_ReportStyle_Upper": "Estimate + 2SE (MICS report convention). Traceability only.",
        "RSE_pct": "Relative standard error (%).", "DesignEffect": "Design effect (unstable in weight-concentrated states; issue #52).",
        "KishEffectiveN": "Kish effective sample size from the weights.", "PSUsInDomain": "Clusters (PSUs) contributing to the domain.",
        "DesignDF": "Design degrees of freedom used for the CI.", "MaxPSUWeightSharePct": "Largest single cluster's share of the domain weight (%).",
        "UnknownStatusAssessed": "TRUE where unknown status was defined and counted (Phase 6 indicators); FALSE for the D1 national antigens.",
        "UnknownStatusN": "Unweighted children with unknown status, counted as not vaccinated (blank if not assessed).",
        "UnknownStatusPctOfDenominator": "Weighted % of the denominator with unknown status (blank if not assessed).",
        "FlagsRaw": "Original flag text from the validated output (blank = no flag).",
        "IsSuppressed": "TRUE if n < 25: estimate withheld and must display as 'Suppressed'.", "IsN25to49": "TRUE if n 25-49 (show in parentheses / caution).",
        "IsRSEOver30": "TRUE if relative SE > 30%.", "IsKishNeffUnder50": "TRUE if Kish effective n < 50.",
        "HasSpecialWarning": "TRUE for the four weight-concentration states (all five indicators).", "SpecialWarningText": "Full warning text to show in tooltips.",
        "DisplayStatus": "Suppressed (n<25) / Interpret with caution / Point estimate only (no CI) / No precision flag. Derived from the flags.",
        "PublishedValue": "Published MICS 2021 value (TC.1.1) for national primary rows where one exists.",
        "DiffFromPublished_pp": "Estimate - PublishedValue (pp). QA and methods notes only.",
        "SourceFile": "Validated output file the row was copied from.", "SourceRowRef": "Row identifier in the source file (lineage)."},
    "FactDTPCategory": {
        "CategoryKey": "Key = CategoryID|DomainKey.", "DomainKey": "-> DimDomain.", "CategoryID": "ZERODOSE / P1_NOT_P3 / P1_AND_P3.",
        "CategoryName": "Display name.", "CategoryOrder": "Stack order.", "AgeGroup": "12-23 months.",
        "UnweightedN": "Unweighted children in the domain.", "WeightedDenominator": "Weighted denominator (normalised).",
        "WeightedNumerator": "Weighted numerator (normalised).", "Estimate": "% of children in the domain (0-100).",
        "SE_pp": "Design-based SE (pp).", "CI95_Lower": "95% CI lower (logit).", "CI95_Upper": "95% CI upper (logit).",
        "FlagsRaw": "Original flags.", "IsSuppressed": "TRUE if n < 25.", "DisplayStatus": "As in FactEstimate.", "SourceFile": "Source file."},
    "FactComparison": {
        "ComparisonKey": "Key = family|IndicatorID|groups.", "ComparisonFamily": "Heterogeneity test (all groups equal) / Two-group equity gap / Zone pair.",
        "FamilySize": "Number of tests in the Holm family (20, 15 or 75).", "IndicatorID": "-> DimIndicator.",
        "DimensionType": "Dimension compared.", "GroupA": "Group A label (or 'All groups in dimension').", "GroupB": "Group B label (blank for Wald tests).",
        "GroupADomainKey": "DomainKey of group A (text; deliberately NOT a relationship).", "GroupBDomainKey": "DomainKey of group B (text; not a relationship).",
        "GroupA_Estimate": "Group A estimate (%).", "GroupB_Estimate": "Group B estimate (%).", "Difference_pp": "A - B (pp).",
        "DifferenceSE_pp": "Design-based SE of the difference (pp), including covariance.", "DifferenceCI95_Lower": "95% CI of the difference, lower (unadjusted).",
        "DifferenceCI95_Upper": "95% CI of the difference, upper (unadjusted).", "RatioAtoB": "A / B (gaps only).",
        "RatioCI95_Lower": "Ratio 95% CI lower.", "RatioCI95_Upper": "Ratio 95% CI upper.",
        "TestType": "Design-adjusted Wald F or design-based t test.", "TestStatistic": "F or t.", "DF1": "Numerator df (F) or df (t).", "DF2": "Denominator df (F only).",
        "PValue": "Unadjusted p-value (may be extremely small; display PValueDisplay).", "Log10P": "log10 of the unadjusted p-value.",
        "PHolm_WithinIndicator": "Zone pairs only: Holm-adjusted p within indicator (15 tests).",
        "PHolm_Family": "Holm-adjusted p within the family (20, 15 or all 75).",
        "Conclusion": "Statistically significant / NOT ROBUST / Not statistically significant. The ONLY field to use for significance wording.",
        "SourceFile": "Source file.", "PValueDisplay": "Unadjusted p as text ('<0.001' or 3 dp).", "PHolmFamilyDisplay": "Holm family p as text.",
        "IsSignificant": "TRUE only if Conclusion = significant.", "IsNotRobust": "TRUE for the 6 NOT ROBUST zone-pair rows.",
        "DuplicatesPenta1Test": "TRUE for zero-dose rows (zero-dose = 100 - Penta1; same test as Penta1, not independent evidence)."},
    "FactUnknownStatus": {
        "UnknownKey": "Key (IndicatorID).", "IndicatorID": "-> DimIndicator.", "Item": "Description.", "AgeGroup": "12-23 months.",
        "UnweightedN": "Unweighted children.", "WeightedPctOf12to23Cohort": "Weighted % of the 12-23 m cohort.",
        "Classification": "How they are classified (not vaccinated).", "SourceFile": "Source file."},
}
REL = [("DimIndicator", "IndicatorID", "FactEstimate", "IndicatorID"), ("DimDomain", "DomainKey", "FactEstimate", "DomainKey"),
       ("DimAnalysis", "AnalysisID", "FactEstimate", "AnalysisID"), ("DimDomain", "DomainKey", "FactDTPCategory", "DomainKey"),
       ("DimIndicator", "IndicatorID", "FactComparison", "IndicatorID"), ("DimIndicator", "IndicatorID", "FactUnknownStatus", "IndicatorID")]

errs = []
lines = ["# Phase 7 Data Dictionary (Power BI datasets)", "",
         "Generated by `outputs/phase7/powerbi/scripts/22b_phase7_data_dictionary.py` from the tables in `outputs/phase7/powerbi/tables/`. "
         "Every column of every table is documented; the script fails otherwise.", "",
         "## General rules", "",
         "- All values are copied from the validated Phase 4-6 outputs (plus the D1 national extension validated by script 22a). Nothing is recalculated in Power BI.",
         "- Percentages are on a 0-100 scale. In Power BI use a decimal format with a % suffix; do NOT apply Power BI's percentage format (it multiplies by 100).",
         "- Weighted denominators/numerators use normalised survey weights: they are NOT numbers of children.",
         "- Blank = not applicable, suppressed, or not assessed (see DisplayStatus / CI_Method / UnknownStatusAssessed).",
         "- Booleans are written as TRUE/FALSE. Text is ASCII only. Files are UTF-8, comma-separated, with a header row.",
         "- Set 'Don't summarize' on every numeric column. Sort DomainLabel by DomainSortOrder; never sort states by a value.", "",
         "## Tables", "", "| Table | Type | Key | Rows | Columns | Description |", "|---|---|---|---|---|---|"]
tabs = {}
for t, (typ, key, desc) in TABLE_DOC.items():
    df = pd.read_csv(os.path.join(TAB, f"{t}.csv"), keep_default_na=False, na_values=[""])
    tabs[t] = df
    lines.append(f"| `{t}` | {typ} | `{key}` | {len(df)} | {df.shape[1]} | {desc} |")
    missing = [c for c in df.columns if c not in COL[t]]
    extra = [c for c in COL[t] if c not in df.columns]
    if missing or extra:
        errs.append((t, missing, extra))
lines += ["", "## Relationships (all one-to-many, single direction, dimension -> fact)", "",
          "| From (one) | To (many) | Cardinality | Cross-filter |", "|---|---|---|---|"]
for a, ak, b, bk in REL:
    lines.append(f"| `{a}[{ak}]` | `{b}[{bk}]` | 1 : * | Single |")
lines += ["", "Deliberately NOT related: `FactComparison[GroupADomainKey/GroupBDomainKey]` (two roles; kept as text to avoid "
          "ambiguous or many-to-many relationships). `DimDomain[ZoneKey]` is a hierarchy attribute, not a relationship.", ""]
for t, df in tabs.items():
    lines += [f"## {t}", "", "| Column | Type in file | Blank values | Description |", "|---|---|---|---|"]
    for c in df.columns:
        typ = {"int64": "Whole number", "float64": "Decimal number", "bool": "TRUE/FALSE", "object": "Text"}.get(str(df[c].dtype), str(df[c].dtype))
        if str(df[c].dtype) == "float64" and df[c].dropna().apply(float.is_integer).all():
            typ = "Whole number (blanks present)"
        lines.append(f"| `{c}` | {typ} | {int(df[c].isna().sum())} | {COL[t].get(c, '**UNDOCUMENTED**')} |")
    lines.append("")
lines += ["## Lineage (source files and hashes at build time)", "", "| Source | Path | SHA-256 |", "|---|---|---|"]
for k, v in man["sources"].items():
    lines.append(f"| {k} | `{v['path']}` | `{v['sha256'][:16]}...` |")
lines += ["", "## Transformations applied (script 22)", "",
          "1. Renamed columns to Power BI-friendly names (e.g. `estimate_pct` -> `Estimate`, `ci95_lower_pct` -> `CI95_Lower`); values unchanged.",
          "2. Added keys: IndicatorID (mapped from Phase 6 indicator names), DomainKey (dimension + survey code), AnalysisID, composite row keys.",
          "3. Harmonised labels: state names taken from p6_estimates.csv (title case, FCT); zone membership parsed from the Phase 5 text code '[n.0]'.",
          "4. Stacked sources into FactEstimate: Phase 6 estimates (285), zero-dose sensitivities S1 and S2 (40; the 20 primary rows of the sensitivity file are identical to Phase 6 and were not duplicated), D1 national antigens (19), WHO-formula dropout sensitivity (20) and the Penta1-Penta3 coverage difference (20; point estimates only).",
          "5. Parsed the flag text into TRUE/FALSE columns and a DisplayStatus label; original text kept in FlagsRaw.",
          "6. Derived comparison Conclusion text from the stored Holm p-values (zone pairs: significant only if p < 0.05 in both Holm families).",
          "7. Added PublishedValue (TC.1.1) to national primary rows for QA and methods notes.",
          "8. No estimate, SE, CI, n, denominator or p-value was recalculated; script 22 reconciles every copied value with its source exactly and stops if any check fails."]
if errs:
    print("DICTIONARY ERRORS:", errs)
    sys.exit(1)
open(os.path.join(P7, "PHASE7_DATA_DICTIONARY.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("dictionary written:", sum(len(v) for v in COL.values()), "columns documented")
