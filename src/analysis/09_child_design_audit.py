"""Phase 3 read-only audit: child file, survey design and weight variables.

Counts, ranges and unweighted frequencies only. No coverage, prevalence,
dropout or association is calculated. Weights are described, never applied.

Usage: python -I 09_child_design_audit.py <sav_dir> <out.json>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyreadstat

sav_dir, out = sys.argv[1:3]
R = {}


def rd(name, cols=None):
    df, meta = pyreadstat.read_sav(os.path.join(sav_dir, f"{name}.sav"),
                                   apply_value_formats=False, usecols=cols)
    return df, meta


def vc(s):
    return {str(k): int(v) for k, v in s.value_counts(dropna=False).sort_index().items()}


def desc(s):
    s = pd.to_numeric(s, errors="coerce")
    nn = s.dropna()
    return {"n": int(len(s)), "missing": int(s.isna().sum()), "zero": int((nn == 0).sum()),
            "negative": int((nn < 0).sum()),
            "min": None if nn.empty else float(nn.min()), "max": None if nn.empty else float(nn.max()),
            "min_positive": None if (nn > 0).sum() == 0 else float(nn[nn > 0].min())}


# ---------- weights and design in every file ----------
R["weights"], R["design"] = {}, {}
for f in ["hh", "hl", "wm", "bh", "fg", "ch", "fs", "mn"]:
    _, meta = pyreadstat.read_sav(os.path.join(sav_dir, f"{f}.sav"), metadataonly=True)
    wcols = [c for c in meta.column_names if "weight" in c.lower()]
    dcols = [c for c in ["HH1", "HH2", "HH6", "HH7", "PSU", "stratum", "survey", "zone"] if c in meta.column_names]
    df, _ = rd(f, wcols + dcols)
    R["weights"][f] = {}
    for w in wcols:
        d = {"label": meta.column_names_to_labels.get(w),
             "type": meta.readstat_variable_types.get(w), "all": desc(df[w])}
        if "survey" in df:
            for sv, g in df.groupby("survey"):
                d[f"survey={int(sv)}"] = desc(g[w])
        R["weights"][f][w] = d
    dd = {"columns_present": dcols}
    if {"PSU", "HH1"} <= set(df):
        dd["PSU_equals_HH1"] = bool((df.PSU == df.HH1).all())
    if {"stratum", "HH7"} <= set(df):
        dd["stratum_equals_HH7"] = bool((df.stratum == df.HH7).all())
    if {"PSU", "stratum"} <= set(df):
        dd["n_PSU"] = int(df.PSU.nunique())
        dd["n_stratum"] = int(df.stratum.nunique())
        dd["PSU_in_multiple_strata"] = int((df.groupby("PSU").stratum.nunique() > 1).sum())
    if {"survey", "HH1"} <= set(df):
        dd["HH1_range_by_survey"] = {int(k): [float(g.HH1.min()), float(g.HH1.max())] for k, g in df.groupby("survey")}
        dd["NICS_rows_with_HH1_below_1851"] = int(((df.survey == 1) & (df.HH1 < 1851)).sum())
        dd["MICS_rows_with_HH1_from_1851"] = int(((df.survey == 0) & (df.HH1 >= 1851)).sum())
        dd["PSU_with_both_surveys"] = int((df.groupby("HH1").survey.nunique() > 1).sum())
    if {"zone", "HH7"} <= set(df):
        dd["states_in_multiple_zones"] = int((df.groupby("HH7").zone.nunique() > 1).sum())
        dd["states_per_zone"] = {str(int(k)): int(v) for k, v in df.groupby("zone").HH7.nunique().items()}
    R["design"][f] = dd

# ---------- child file ----------
ch, cmeta = rd("ch")
lab = cmeta.variable_value_labels
C = {}
C["value_labels"] = {v: lab.get(v) for v in ["UF17", "HH6", "HH7", "zone", "survey", "melevel",
                                               "windex5", "ethnicity", "CAGE_6", "CAGE_11", "UB1D", "UB1M", "UB1Y", "HL4"]}
done = ch.UF17 == 1
C["UF17"] = vc(ch.UF17)
C["n_completed"] = int(done.sum())
# ages
C["CAGE"] = desc(ch.CAGE)
C["CAGED"] = desc(ch.CAGED)
C["UB2"] = vc(ch.UB2)
C["CAGE_6"] = vc(ch.CAGE_6)
C["CAGE_11"] = vc(ch.CAGE_11)
c = ch[done]
C["completed_CAGE_missing"] = int(c.CAGE.isna().sum())
C["completed_CAGE_outside_0_59"] = int(((c.CAGE < 0) | (c.CAGE > 59)).sum())
C["completed_UB2_outside_0_4"] = int(((c.UB2 < 0) | (c.UB2 > 4)).sum())
C["CAGE_floor_div_12_ne_UB2"] = int((np.floor(c.CAGE / 12) != c.UB2).sum())
C["CAGE_ne_floor_CAGED_div_30.4375"] = int((np.floor(c.CAGED / 30.4375) != c.CAGE).sum())
C["UB1D_values_over_31"] = vc(c.UB1D[c.UB1D > 31])
C["UB1M_values_over_12"] = vc(c.UB1M[c.UB1M > 12])
C["UB1Y"] = vc(c.UB1Y)
C["interview_year_month"] = vc(c.UF7Y * 100 + c.UF7M)
# derived age check against DOB and interview date (complete DOB only)
ok = c.UB1D.between(1, 31) & c.UB1M.between(1, 12)
dob = pd.to_datetime(dict(year=c.UB1Y[ok], month=c.UB1M[ok], day=c.UB1D[ok]), errors="coerce")
iv = pd.to_datetime(dict(year=c.UF7Y[ok], month=c.UF7M[ok], day=c.UF7D[ok]), errors="coerce")
days = (iv - dob).dt.days
C["complete_DOB_n"] = int(ok.sum())
C["complete_DOB_days_ne_CAGED"] = int((days != c.CAGED[ok]).sum())
C["completed_without_complete_DOB"] = int((~ok).sum())
# background variables (unweighted counts among completed interviews)
for v in ["HH6", "zone", "HH7", "survey", "melevel", "windex5", "windex5MICS", "ethnicity", "HL4"]:
    C[f"completed_{v}"] = vc(c[v])
C["windex5_by_UF17_not_1"] = vc(ch.windex5[~done])
C["melevel_by_UF17_not_1"] = vc(ch.melevel[~done])
# eligibility cross-check with household and household-listing files
hh, _ = rd("hh", ["HH1", "HH2", "HH46", "HH51"])
hl, _ = rd("hl", ["HH1", "HH2", "HL1", "HL6", "HL20"])
C["hh_sum_HH51"] = float(hh.HH51.sum())
C["hh_HH46"] = vc(hh.HH46)
C["hl_age_under5_rows"] = int((hl.HL6 < 5).sum())
C["hl_HL6_codes_over_95"] = vc(hl.HL6[hl.HL6 > 95])
k = ["HH1", "HH2"]
u5 = hl[hl.HL6 < 5].rename(columns={"HL1": "LN"})[k + ["LN", "HL20"]]
m = u5.merge(ch[k + ["LN", "UF4"]], on=k + ["LN"], how="outer", indicator=True)
C["hl_under5_vs_ch"] = vc(m._merge)
m2 = m[m._merge == "both"]
C["ch_UF4_equals_hl_HL20"] = int((m2.UF4 == m2.HL20).sum())
C["ch_UF4_ne_hl_HL20"] = int((m2.UF4 != m2.HL20).sum())
R["child"] = C

json.dump(R, open(out, "w"), indent=1, default=str)
print(json.dumps(R["child"], indent=0, default=str)[:6000])
