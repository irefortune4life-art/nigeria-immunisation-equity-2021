"""Targeted read-only checks on WHO workbooks: logical-key duplicates, the
odd null row, value-type issues, and Nigeria survey rows. Prints results.

Usage: python -I 03_who_key_checks.py <who_dir>
"""
import os
import sys

import pandas as pd

w = sys.argv[1]
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_colwidth", 60)

cov = pd.read_excel(os.path.join(w, "coverage-data.xlsx"), sheet_name="Data")
print("coverage rows with null CODE:\n", cov[cov.CODE.isna()].to_string())
print("NAME null by GROUP:", cov[cov.NAME.isna()].GROUP.value_counts(dropna=False).to_dict(),
      "codes:", cov[cov.NAME.isna()].CODE.unique()[:15])
k = ["GROUP", "CODE", "YEAR", "ANTIGEN", "COVERAGE_CATEGORY"]
print("coverage logical-key duplicates:", int(cov.duplicated(k).sum()))
print("coverage out of 0-100:", int((cov.COVERAGE > 100).sum()), "above 100;", int((cov.COVERAGE < 0).sum()), "below 0")
print("coverage >100 by category:", cov[cov.COVERAGE > 100].COVERAGE_CATEGORY.value_counts().to_dict())
nga = cov[(cov.CODE == "NGA") & (cov.COVERAGE_CATEGORY == "WUENIC")]
print("NGA WUENIC antigens:", sorted(nga.ANTIGEN.unique()), "years", nga.YEAR.min(), nga.YEAR.max())
print("NGA WUENIC null coverage rows:", int(nga.COVERAGE.isna().sum()))
print("GROUP values:", cov.GROUP.value_counts().to_dict())

wm = pd.read_excel(os.path.join(w, "wuenic-input-to-pdf.xlsx"), sheet_name="wuenic_master")
print("wuenic_master key dups (ISO,Vaccine,Year):", int(wm.duplicated(["ISOCountryCode", "Vaccine", "Year"]).sum()))
n = wm[wm.ISOCountryCode == "NGA"]
print("wuenic_master NGA rows", len(n), "vaccines", sorted(n.Vaccine.unique()), "years", n.Year.min(), n.Year.max())
print("GradeOfConfidence values:", sorted(wm.GradeOfConfidence.unique()))
rm = pd.read_excel(os.path.join(w, "wuenic-input-to-pdf.xlsx"), sheet_name="ReadMe", header=None)
print("ReadMe:\n", rm.to_string())

sv = pd.read_excel(os.path.join(w, "coverage-survey-data.xlsx"), sheet_name="survey_output", header=1)
print("survey cols:", list(sv.columns), "rows", len(sv))
print("survey exact dups:", int(sv.duplicated().sum()))
ns = sv[sv.ISO3 == "NGA"]
print("NGA survey rows", len(ns))
print(ns.groupby(["surveyNameEnglish", "collectBegin", "collectEnd"], dropna=False).size().to_string())
m = ns[ns.surveyNameEnglish.astype(str).str.contains("2021", na=False)]
print("NGA 2021 survey rows:", len(m))
print(m.head(40).to_string())
print("evidence values:", sv.evidence.value_counts().to_dict())
print("validity values:", sv.validity.value_counts().to_dict())
print("coverage dtype sample non-numeric:", sv[pd.to_numeric(sv.coverage, errors="coerce").isna() & sv.coverage.notna()].coverage.unique()[:10])

oi = pd.read_excel(os.path.join(w, "other-indicators-data.xlsx"), sheet_name="Data")
num = pd.to_numeric(oi.VALUE, errors="coerce")
print("other-indicators VALUE: numeric", int(num.notna().sum()), "text", int((num.isna() & oi.VALUE.notna()).sum()), "null", int(oi.VALUE.isna().sum()))
print("other-indicators key dups:", int(oi.duplicated(["ISO_3_CODE", "YEAR", "INDCODE"]).sum()))
z = oi[oi.INDCODE.astype(str).str.contains("ZERO|ZD", case=False, na=False)].INDCODE.unique()
print("zero-dose-like INDCODEs:", z[:20])
