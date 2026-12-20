"""Phase 3 read-only audit of immunisation-module codes and skip patterns in ch.sav.

Unweighted counts of codes only, over ALL children who answered the module
(ages 0-3, all of them pooled). These are not coverage estimates: there is no
age-cohort restriction, no weighting, and no card+recall combination.
"Yes" and "No" recall answers are reported only as a combined "valid answer" count.

Usage: python -I 10_immunisation_codes_audit.py <ch.sav> <out_dir>
"""
import json
import os
import sys

import pandas as pd
import pyreadstat

sav, outdir = sys.argv[1:3]
df, meta = pyreadstat.read_sav(sav, apply_value_formats=False)
R = {}
done = df.UF17 == 1

ANTIGENS = ["B", "H0", "P0", "P1", "P2", "P3", "I", "PENTA1", "PENTA2", "PENTA3",
            "PCV1", "PCV2", "PCV3", "N1", "MV", "N2", "Y", "Z1", "Z2"]


def dclass(x):
    if pd.isna(x): return "blank"
    x = int(x)
    if x == 0: return "00 not given"
    if 1 <= x <= 31: return "day 1-31"
    if x in (44, 66, 97, 98, 99): return str(x)
    return f"other {x}"


def mclass(x):
    if pd.isna(x): return "blank"
    x = int(x)
    if x == 0: return "00"
    if 1 <= x <= 12: return "month 1-12"
    if x in (44, 66, 97, 98, 99): return str(x)
    return f"other {x}"


def yclass(x):
    if pd.isna(x): return "blank"
    x = int(x)
    if x == 0: return "0000"
    if 2015 <= x <= 2021: return "year 2015-2021"
    if x in (4444, 6666, 9997, 9998, 9999): return str(x)
    return f"other {x}"


rows, combos = [], []
dob_ok = df.UB1D.between(1, 31) & df.UB1M.between(1, 12) & df.UB1Y.between(2015, 2021)
dob = pd.to_datetime(dict(year=df.UB1Y.where(dob_ok), month=df.UB1M.where(dob_ok), day=df.UB1D.where(dob_ok)), errors="coerce")
iv = pd.to_datetime(dict(year=df.UF7Y, month=df.UF7M, day=df.UF7D), errors="coerce")
for a in ANTIGENS:
    d, m, y = df[f"IM6{a}D"], df[f"IM6{a}M"], df[f"IM6{a}Y"]
    dc, mc, yc = d.map(dclass), m.map(mclass), y.map(yclass)
    r = {"antigen_code": a, "variable_day": f"IM6{a}D", "label": meta.column_names_to_labels[f"IM6{a}D"]}
    for k, v in dc.value_counts().items():
        r[f"day: {k}"] = int(v)
    for k, v in yc.value_counts().items():
        r[f"year: {k}"] = int(v)
    for k, v in mc.value_counts().items():
        r[f"month: {k}"] = int(v)
    full = dc.eq("day 1-31") & mc.eq("month 1-12") & yc.eq("year 2015-2021")
    dt = pd.to_datetime(dict(year=y.where(full), month=m.where(full), day=d.where(full)), errors="coerce")
    r["full numeric date"] = int(full.sum())
    r["impossible calendar date"] = int((full & dt.isna()).sum())
    r["date after interview"] = int((dt > iv).sum())
    r["date before complete DOB"] = int((dt < dob).sum())
    rows.append(r)
    t = pd.crosstab(dc, [mc, yc])
    for (dk), row in t.iterrows():
        for (mk, yk), n in row.items():
            if n:
                combos.append({"antigen_code": a, "day_class": dk, "month_class": mk, "year_class": yk, "n": int(n)})

codes = pd.DataFrame(rows).fillna(0)
pd.DataFrame(combos).to_csv(os.path.join(outdir, "im6_code_combinations.csv"), index=False)
codes.to_csv(os.path.join(outdir, "im6_code_counts.csv"), index=False)

# out-of-order dates within series (card), counts only
order = {}
for s in [["P1", "P2", "P3"], ["PENTA1", "PENTA2", "PENTA3"], ["PCV1", "PCV2", "PCV3"], ["N1", "N2"]]:
    dts = {}
    for a in s:
        d, m, y = df[f"IM6{a}D"], df[f"IM6{a}M"], df[f"IM6{a}Y"]
        ok = d.between(1, 31) & m.between(1, 12) & y.between(2015, 2021)
        dts[a] = pd.to_datetime(dict(year=y.where(ok), month=m.where(ok), day=d.where(ok)), errors="coerce")
    for i in range(len(s) - 1):
        a, b = s[i], s[i + 1]
        both = dts[a].notna() & dts[b].notna()
        order[f"{b}<{a}"] = int((both & (dts[b] < dts[a])).sum())
        order[f"{b}=={a}"] = int((both & (dts[b] == dts[a])).sum())
        order[f"{b} dated, {a} not dated"] = int((dts[b].notna() & dts[a].isna()).sum())
R["series_order"] = order
R["HepB0_date_equals_Penta1_date"] = None
d0 = {}
for a in ["H0", "PENTA1"]:
    d, m, y = df[f"IM6{a}D"], df[f"IM6{a}M"], df[f"IM6{a}Y"]
    ok = d.between(1, 31) & m.between(1, 12) & y.between(2015, 2021)
    d0[a] = pd.to_datetime(dict(year=y.where(ok), month=m.where(ok), day=d.where(ok)), errors="coerce")
R["HepB0_date_equals_Penta1_date"] = int((d0["H0"].notna() & (d0["H0"] == d0["PENTA1"])).sum())
R["HepB0_date_after_Penta1_date"] = int((d0["H0"].notna() & d0["PENTA1"].notna() & (d0["H0"] > d0["PENTA1"])).sum())

# recall and other single-answer items: universe and invalid/DK/NR counts (yes/no pooled)
rec = {}
for v in ["IM2", "IM3", "IM5", "IM7", "IM8A", "IM8B", "IM8C", "IM8D", "IM8E", "IM9", "IM11", "IM12A", "IM12B", "IM12C",
          "IM12D", "IM14", "IM15", "IM16", "IM17", "IM18", "IM19", "IM20", "IM21", "IM22", "IM23", "IM26", "IM26A",
          "IM27", "IM27A", "IM27B", "IM30"]:
    if v not in df:
        rec[v] = "NOT IN FILE"
        continue
    s = df[v]
    labs = meta.variable_value_labels.get(v, {})
    vc = s.value_counts(dropna=False)
    out = {"label": meta.column_names_to_labels.get(v), "answered": int(s.notna().sum()),
           "blank": int(s.isna().sum()), "blank_among_completed": int(s[done].isna().sum()),
           "answered_among_not_completed": int(s[~done].notna().sum())}
    if v in ("IM18", "IM21", "IM23", "IM26A"):
        out["counts_1_to_7"] = int(s.between(1, 7).sum())
        out["code_0"] = int((s == 0).sum())
    elif v in ("IM2", "IM3", "IM5", "IM15", "IM30"):
        out["all_codes"] = {f"{int(k)} {labs.get(k, '')}": int(n) for k, n in vc.items() if pd.notna(k)}
    else:
        out["valid_1_or_2"] = int(s.isin([1, 2]).sum())
    out["code_8_DK"] = int((s == 8).sum()) if v not in ("IM2", "IM5") else None
    out["code_9_NR"] = int((s == 9).sum())
    out["unlabelled_values"] = sorted({float(k) for k in vc.index if pd.notna(k) and k not in labs and not (v in ("IM18", "IM21", "IM23", "IM26A") and 1 <= k <= 7)})
    rec[v] = out
R["recall_and_filters"] = rec

# skip-pattern checks
sk = {}
c = df[done]
sk["IM2_answered_by_UB2"] = {str(int(k)): [int(g.IM2.notna().sum()), int(g.IM2.isna().sum())] for k, g in c.groupby("UB2")}
sk["IM6_day_answered_vs_IM5"] = {str(k): [int(g.IM6BD.notna().sum()), int(g.IM6BD.isna().sum())] for k, g in c.groupby(c.IM5.fillna(-1))}
sk["IM3_answered_vs_IM2"] = {str(k): [int(g.IM3.notna().sum()), int(g.IM3.isna().sum())] for k, g in c.groupby(c.IM2.fillna(-1))}
sk["IM11_answered_vs_IM2_IM5"] = {f"IM2={a},IM5={b}": [int(g.IM11.notna().sum()), int(g.IM11.isna().sum())]
                                 for (a, b), g in c.groupby([c.IM2.fillna(-1), c.IM5.fillna(-1)])}
sk["IM14_answered_vs_IM11"] = {str(k): [int(g.IM14.notna().sum()), int(g.IM14.isna().sum())] for k, g in c.groupby(c.IM11.fillna(-1))}
sk["IM8_answered_vs_IM5 (IM7 not stored)"] = {str(k): [int(g.IM8A.notna().sum()), int(g.IM8B.notna().sum()), int(g.IM8A.isna().sum())] for k, g in c.groupby(c.IM5.fillna(-1))}
sk["IM8A_vs_CAGE_months"] = {"answered_min_CAGE": float(c.CAGE[c.IM8A.notna()].min()), "B_answered_min_CAGE": float(c.CAGE[c.IM8B.notna()].min())}
sk["IM12A_vs_IM12B_answered"] = [int(c.IM12A.notna().sum()), int(c.IM12B.notna().sum())]
sk["IM31_any_answered_by_UB2"] = {}
im31 = [v for v in df.columns if v.startswith("IM31")]
any31 = c[im31].apply(lambda s: s.astype(str).str.strip().ne("") & s.notna()).any(axis=1)
sk["IM31_any_answered_by_UB2"] = {str(int(k)): int(any31[c.UB2 == k].sum()) for k in sorted(c.UB2.dropna().unique())}
sk["IM31_any_answered_by_CAGE_11"] = {str(int(k)): int(any31[c.CAGE_11 == k].sum()) for k in sorted(c.CAGE_11.dropna().unique())}
sk["IM6_day_code0_with_month_present"] = int(((c.IM6BD == 0) & c.IM6BM.notna()).sum())
R["skip_checks"] = sk
R["im6_code_summary"] = codes.to_dict(orient="records")
json.dump(R, open(os.path.join(outdir, "immunisation_codes_audit.json"), "w"), indent=1, default=str)
print(json.dumps({k: R[k] for k in ["series_order", "HepB0_date_equals_Penta1_date", "HepB0_date_after_Penta1_date", "skip_checks"]}, indent=0, default=str))
