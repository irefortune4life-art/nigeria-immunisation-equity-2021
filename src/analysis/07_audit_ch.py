"""Read-only structural audit of ch.sav against the IHSN metadata.
Produces counts and cross-tabulations only. No coverage, prevalence or other
immunisation estimate is calculated. Unweighted throughout.

Usage: python -I 07_audit_ch.py <ch.sav> <metadata_dictionary.csv> <out.json>
"""
import json
import sys

import pandas as pd
import pyreadstat

sav, dic_path, out = sys.argv[1:4]
df, meta = pyreadstat.read_sav(sav, apply_value_formats=False, user_missing=True)
dic = pd.read_csv(dic_path)
dic = dic[dic.file_name == "ch"]
R = {}

def vc(s):
    return {str(k): int(v) for k, v in s.value_counts(dropna=False).sort_index().items()}

def xt(a, b):
    t = pd.crosstab(df[a].fillna(-1), df[b].fillna(-1))
    return {str(i): {str(c): int(t.loc[i, c]) for c in t.columns} for i in t.index}

# 1. shape and metadata agreement
R["rows"], R["cols"] = int(df.shape[0]), int(df.shape[1])
R["metadata_vars"] = int(len(dic))
mv, dv = set(dic.variable), set(df.columns)
R["vars_in_metadata_not_in_sav"] = sorted(mv - dv)
R["vars_in_sav_not_in_metadata"] = sorted(dv - mv)
mism = []
for r in dic.itertuples():
    if r.variable in df.columns and pd.notna(r.valid_n_metadata):
        n = int(df[r.variable].notna().sum())
        if n != int(r.valid_n_metadata):
            mism.append({"var": r.variable, "metadata_valid": int(r.valid_n_metadata), "sav_nonmissing": n})
R["valid_count_mismatches"] = mism
R["n_vars_checked"] = int(sum(1 for r in dic.itertuples() if r.variable in df.columns and pd.notna(r.valid_n_metadata)))

# 2. identifiers and duplicates
key = ["HH1", "HH2", "LN"] if "LN" in df.columns else ["UF1", "UF2", "UF3"]
R["key_used"] = key
R["duplicate_keys"] = int(df.duplicated(key).sum())
R["duplicate_rows"] = int(df.duplicated().sum())
R["HH1_eq_UF1"] = bool((df.HH1 == df.UF1).all())
R["HH2_eq_UF2"] = bool((df.HH2 == df.UF2).all())

# 3. sample membership vs weights
R["survey"] = vc(df.survey)
R["survey_x_chweightMICS_missing"] = xt("survey", "chweightMICS").__len__() and {
    str(s): {"missing": int(g.chweightMICS.isna().sum()), "present": int(g.chweightMICS.notna().sum())}
    for s, g in df.groupby("survey")}
R["survey_x_chweight_missing"] = {str(s): {"missing": int(g.chweight.isna().sum()), "zero": int((g.chweight == 0).sum()),
                                           "positive": int((g.chweight > 0).sum())} for s, g in df.groupby("survey")}
R["survey_x_chweightMICS_zero"] = {str(s): int((g.chweightMICS == 0).sum()) for s, g in df.groupby("survey")}
R["survey_x_windex5MICS_missing"] = {str(s): int(g.windex5MICS.isna().sum()) for s, g in df.groupby("survey")}

# 4. interview result vs age vs weight
R["UF17"] = vc(df.UF17)
R["UF17_x_CAGE_missing"] = {str(u): {"CAGE_missing": int(g.CAGE.isna().sum()), "CAGE_present": int(g.CAGE.notna().sum())}
                           for u, g in df.groupby("UF17")}
R["UF17_x_chweight_zero"] = {str(u): {"zero": int((g.chweight == 0).sum()), "positive": int((g.chweight > 0).sum())}
                            for u, g in df.groupby("UF17")}

# 5. design variables
R["PSU_distinct"] = int(df.PSU.nunique())
R["PSU_distinct_completed_interviews"] = int(df.loc[df.UF17 == 1, "PSU"].nunique())
R["PSU_distinct_by_survey"] = {str(s): int(g.PSU.nunique()) for s, g in df.groupby("survey")}
R["PSU_in_both_surveys"] = int(len(set(df.loc[df.survey == 0, "PSU"]) & set(df.loc[df.survey == 1, "PSU"])))
R["PSU_eq_HH1"] = bool((df.PSU == df.HH1).all())
R["stratum_distinct"] = int(df.stratum.nunique())
R["stratum_eq_HH7"] = bool((df.stratum == df.HH7).all())
R["PSU_nested_in_stratum"] = bool(df.groupby("PSU").stratum.nunique().max() == 1)
R["NICS_children_by_state_HH7"] = vc(df.loc[df.survey == 1, "HH7"])
R["states_with_NICS"] = int(df.loc[df.survey == 1, "HH7"].nunique())

# 6. immunisation module universe (issue 18): who has IM2 answered, by age in years
df["_age_y"] = (df.CAGE // 12)
R["IM2_answered_by_age_years"] = {str(a): {"answered": int(g.IM2.notna().sum()), "not": int(g.IM2.isna().sum())}
                                  for a, g in df[df.UF17 == 1].groupby("_age_y")}
R["IM2_by_survey_completed"] = {str(s): {"answered": int(g.IM2.notna().sum()), "not": int(g.IM2.isna().sum())}
                               for s, g in df[df.UF17 == 1].groupby("survey")}

# 7. cohort sizes (unweighted counts only, completed interviews)
c = df[df.UF17 == 1]
R["unweighted_n_12_23m"] = int(c.CAGE.between(12, 23).sum())
R["unweighted_n_24_35m"] = int(c.CAGE.between(24, 35).sum())
R["unweighted_n_12_23m_by_survey"] = {str(s): int(g.CAGE.between(12, 23).sum()) for s, g in c.groupby("survey")}
R["sum_chweight_12_23m"] = round(float(c.loc[c.CAGE.between(12, 23), "chweight"].sum()), 1)
R["sum_chweight_24_35m"] = round(float(c.loc[c.CAGE.between(24, 35), "chweight"].sum()), 1)
R["sum_chweightMICS_12_23m"] = round(float(c.loc[c.CAGE.between(12, 23), "chweightMICS"].sum()), 1)

# 8. rotavirus / special codes presence
R["rota_like_vars"] = [v for v in df.columns if "ROTA" in v.upper() or v.upper().startswith("IM6R")]
R["windex5_codes"] = vc(df.windex5)
R["windex5_code0_by_survey_UF17"] = {f"survey{s}_UF17{u}": int(((df.windex5 == 0) & (df.survey == s) & (df.UF17 == u)).sum())
                                     for s in (0, 1) for u in sorted(df.UF17.dropna().unique())
                                     if ((df.windex5 == 0) & (df.survey == s) & (df.UF17 == u)).any()}
R["user_missing_ranges_defined"] = {k: str(v) for k, v in list(meta.missing_ranges.items())[:20]}

json.dump(R, open(out, "w"), indent=1, default=str)
print(json.dumps(R, indent=1, default=str))
