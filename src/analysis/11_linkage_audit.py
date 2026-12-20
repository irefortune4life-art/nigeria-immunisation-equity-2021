"""Phase 3 read-only file-linkage audit. Builds key-only joins in memory to count
matches, duplicates and inconsistencies. Saves no merged dataset: only counts.

Usage: python -I 11_linkage_audit.py <sav_dir> <out.json>
"""
import json
import os
import sys

import pandas as pd
import pyreadstat

d, out = sys.argv[1:3]


def rd(f, cols):
    df, _ = pyreadstat.read_sav(os.path.join(d, f"{f}.sav"), usecols=cols)
    return df


def link(name, left, right, lk, rk, expect):
    """Count a left->right key join without keeping the joined data."""
    L = left.copy()
    Rr = right.copy()
    Rr.columns = [f"r_{c}" if c not in rk else c for c in Rr.columns]
    if lk != rk:
        L = L.rename(columns=dict(zip(lk, rk)))
    r_dup = int(Rr.duplicated(rk, keep=False).sum())
    l_dup = int(L.duplicated(rk, keep=False).sum())
    m = L.merge(Rr, on=rk, how="outer", indicator=True)
    res = {"left_key": lk, "right_key": rk, "expected": expect,
           "left_rows": len(L), "right_rows": len(Rr),
           "left_key_duplicates": l_dup, "right_key_duplicates": r_dup,
           "left_missing_key": int(L[rk].isna().any(axis=1).sum()),
           "matched": int((m._merge == "both").sum()),
           "left_only": int((m._merge == "left_only").sum()),
           "right_only": int((m._merge == "right_only").sum())}
    R[name] = res
    return m[m._merge == "both"], m


R = {}
ID = ["HH1", "HH2"]
hh = rd("hh", ID + ["HH6", "HH7", "survey", "HH46", "windex5", "hhweight", "PSU", "HH26B", "HH47"])
hl = rd("hl", ID + ["HL1", "HL4", "HL6", "HL8", "HL9", "HL10", "HL14", "HL20", "melevel", "survey"])
ch = rd("ch", ID + ["LN", "UF4", "UF17", "HH6", "HH7", "survey", "windex5", "PSU", "HL4", "UB2", "CAGE", "melevel"])
wm = rd("wm", ID + ["LN", "WM3", "WM17", "welevel", "survey", "windex5", "HH7", "stratum"])
mn = rd("mn", ID + ["LN", "MWM3", "MWM17", "survey"])
fs = rd("fs", ID + ["LN", "FS3", "FS4", "FS17", "survey"])
bh = rd("bh", ID + ["LN", "BHLN", "BH5", "BH7", "BH8"])
fg = rd("fg", ID + ["LN", "FGLN"])

# household level
R["hh_unique_HH1_HH2"] = int(not hh.duplicated(ID).any())
R["hh_HH46_by_survey"] = {f"{int(s)}:{int(r)}": int(n) for (s, r), n in hh.groupby(["survey", "HH46"]).size().items()}
_, m = link("hl->hh", hl[ID], hh[ID + ["HH46"]], ID, ID, "many-to-one")
R["hh_without_hl_rows_by_HH46"] = {str(int(k)): int(v) for k, v in m[m._merge == "right_only"].r_HH46.value_counts().items()}
R["hl_households_HH46"] = {str(int(k)): int(v) for k, v in hh[hh.set_index(ID).index.isin(hl.set_index(ID).index)].HH46.value_counts().items()}

# child file
b, _ = link("ch->hh", ch, hh, ID, ID, "many-to-one")
R["ch->hh_hh_HH46_for_matched"] = {str(int(k)): int(v) for k, v in b.r_HH46.value_counts().items()}
R["ch->hh_inconsistent"] = {v: int((b[v] != b[f"r_{v}"]).sum()) for v in ["HH6", "HH7", "survey", "PSU"]}
R["ch->hh_windex5_differs_completed"] = int(((b.windex5 != b.r_windex5) & (b.UF17 == 1)).sum())
b, _ = link("ch->hl (child)", ch, hl, ID + ["LN"], ID + ["HL1"], "one-to-one")
R["ch->hl_inconsistent"] = {"sex HL4": int((b.HL4 != b.r_HL4).sum()),
                            "HL6 age != UB2 (completed)": int(((b.r_HL6 != b.UB2) & (b.UF17 == 1)).sum()),
                            "hl HL6 >= 5": int((b.r_HL6 >= 5).sum()),
                            "UF4 != HL20": int((b.UF4 != b.r_HL20).sum()),
                            "melevel differs": int((b.melevel != b.r_melevel).sum()),
                            "HL10 != LN": int((b.r_HL10 != b.HL1).sum())}
hl10 = hl[hl.HL10.notna() & (hl.HL10 > 0)]
R["hl_rows_HL10_nonzero"] = len(hl10)
# caretaker and mother
care = ch[ID + ["UF4", "survey", "UF17"]].rename(columns={"UF4": "HL1"})
b, m = link("ch caretaker (UF4)->hl", care, hl[ID + ["HL1", "HL4", "HL6"]], ID + ["HL1"], ID + ["HL1"], "many-to-one")
R["caretaker_sex"] = {str(int(k)): int(v) for k, v in b.r_HL4.value_counts().items()}
R["caretaker_age_under15"] = int((b.r_HL6 < 15).sum())
R["caretaker_age_15_49"] = int(b.r_HL6.between(15, 49).sum())
chm = ch.merge(hl[ID + ["HL1", "HL14"]].rename(columns={"HL1": "LN"}), on=ID + ["LN"], how="left")
R["ch_natural_mother_in_household_HL14"] = {"present": int((chm.HL14 > 0).sum()), "absent_or_missing": int((~(chm.HL14 > 0)).sum())}
R["ch_UF4_equals_HL14"] = int((chm.UF4 == chm.HL14).sum())
mom = chm[chm.HL14 > 0][ID + ["HL14", "survey", "melevel", "UF17"]].rename(columns={"HL14": "LN"})
b, m = link("ch natural mother (HL14)->wm", mom, wm[ID + ["LN", "WM17", "welevel"]], ID + ["LN"], ID + ["LN"], "many-to-one")
R["ch mother->wm matched_by_survey"] = {str(int(k)): int(v) for k, v in b.survey.value_counts().items()}
R["ch mother->wm unmatched_by_survey"] = {str(int(k)): int(v) for k, v in m[m._merge == "left_only"].survey.value_counts().items()}
R["ch mother->wm WM17_of_matched"] = {str(int(k)): int(v) for k, v in b.r_WM17.value_counts().items()}
bc = b[(b.r_WM17 == 1) & (b.UF17 == 1)]
R["ch melevel vs wm welevel (completed both)"] = {"compared": len(bc), "differ": int((bc.melevel != bc.r_welevel).sum())}
R["ch melevel vs wm welevel crosstab"] = {f"{a}|{c}": int(n) for (a, c), n in bc.groupby(["melevel", "r_welevel"]).size().items() if a != c}
# birth history -> child
bhl = bh[bh.BH8.notna() & (bh.BH8 > 0)][ID + ["LN", "BHLN", "BH8"]].rename(columns={"BH8": "CLN"})
chk = ch[ID + ["LN"]].rename(columns={"LN": "CLN"})
b, m = link("bh (BH8 child line)->ch", bhl, chk, ID + ["CLN"], ID + ["CLN"], "one-to-one where child under 5 and listed")
# individual files to household listing
for f, df, ln in [("wm", wm, "LN"), ("mn", mn, "LN"), ("fs", fs, "LN")]:
    link(f"{f}->hl", df[ID + [ln]].rename(columns={ln: "HL1"}), hl[ID + ["HL1"]], ID + ["HL1"], ID + ["HL1"], "one-to-one")
    link(f"{f}->hh", df[ID], hh[ID], ID, ID, "many-to-one (wm, mn) / one-to-one (fs)")
R["wm WM3 != LN (WM3 present)"] = int(((wm.WM3 != wm.LN) & wm.WM3.notna()).sum())
R["wm WM3 missing by WM17"] = {str(int(k)): int(v) for k, v in wm[wm.WM3.isna()].WM17.value_counts().items()}
R["wm HH7 missing by WM17"] = {str(int(k)): int(v) for k, v in wm[wm.HH7.isna()].WM17.value_counts().items()}
R["mn MWM3 missing by MWM17"] = {str(int(k)): int(v) for k, v in mn[mn.MWM3.isna()].MWM17.value_counts().items()}
R["fs FS3 != LN"] = int((fs.FS3 != fs.LN).sum())
b, _ = link("fs->hh selected child (HH26B)", fs[ID + ["LN"]], hh[ID + ["HH26B"]].rename(columns={"HH26B": "LN"}).dropna(), ID + ["LN"], ID + ["LN"], "one-to-one")
link("bh->wm", bh[ID + ["LN"]], wm[ID + ["LN"]], ID + ["LN"], ID + ["LN"], "many-to-one")
link("fg->wm", fg[ID + ["LN"]], wm[ID + ["LN"]], ID + ["LN"], ID + ["LN"], "many-to-one")
R["survey values per file"] = {f: sorted(int(x) for x in df.survey.dropna().unique()) for f, df in
                               [("hh", hh), ("hl", hl), ("ch", ch), ("wm", wm), ("mn", mn), ("fs", fs)]}
json.dump(R, open(out, "w"), indent=1, default=str)
for k, v in R.items():
    print(k, json.dumps(v, default=str)[:400])
