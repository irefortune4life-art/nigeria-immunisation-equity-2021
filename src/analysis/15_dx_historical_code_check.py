"""Phase 4 follow-up: emulate the EXACT historical mics2vcqi rules behind DX1 and DX2.

Does not modify script 13 or its outputs. It loads script 13's definitions (everything before the run
loop), patches the evidence() function in memory with two extra, clearly named options, and writes new
aggregate files only.

  HX1 = mics2vcqi v1.01-v1.04 (commits 1f9a2d2 2021-10-28 .. d765197 2022-03-29), Step03 lines 829-846:
        num_opv = IM18 - 1 if OPV0_HIST==1 & IM18 != 8;  dose k from recall if HIST==1 & 7 >= count >= k;
        dose 1 also if HIST==1 & count == 8.   (Applies to OPV, Penta, PCV.)
  HX2 = mics2vcqi v1.02+ (commit 8c1e9f3 2021-11-10, unchanged to v1.07), Step03 HepB0 block:
        HepB0 card date wiped if hepb0 == penta1 or hepb0 > penta1, with Stata missing-value semantics
        (missing date = +infinity; no !missing() guard on the replace lines). Tick marks (44) are kept.

Usage: python -I 15_dx_historical_code_check.py <scripts_dir> <ch.sav> <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

scripts_dir, sav, outdir = sys.argv[1:4]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
defs = src[:src.index("BASE = dict(")]


def patch(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


HX1 = '''        e = eq(c[ever], 1)
        if o.get("HX1"):
            raw = c[cnt]
            n = raw.copy()
            if name == "OPV":
                n = n.where(~(eq(c.IM17, 1) & (raw != 8).to_numpy()), raw - 1)
            for k in (1, 2, 3):
                got = e & n.between(k, 7).fillna(False).to_numpy()
                if k == 1:
                    got |= e & eq(n, 8)
                rec[f"{name}{k}"] |= nh & got
            continue
'''
HX2 = '''    if o.get("HX2"):
        def stata_date(code):
            dd, mm, yy = (c[f"IM6{code}{x}"] for x in "DMY")
            bad = [0, 44, 4444, 66, 6666]
            ok = dd.between(1, 31) & mm.between(1, 12) & yy.between(1900, 2100) & ~dd.isin(bad)
            t = pd.to_datetime(dict(year=yy.where(ok), month=mm.where(ok), day=dd.where(ok)), errors="coerce")
            return t.map(lambda x: np.inf if pd.isna(x) else x.toordinal()).to_numpy(dtype=float)
        h, p = stata_date("H0"), stata_date("PENTA1")
        wipe = h >= p                                   # == or >, missing = +inf (Stata)
        tick = eq(c.IM6H0D, 44) | eq(c.IM6H0M, 44) | eq(c.IM6H0Y, 44)
        card["HepB0"] &= tick | ~wipe
    nh = ~holder
'''
defs = patch(defs, "        e = eq(c[ever], 1)\n", HX1)
defs = patch(defs, "    nh = ~holder\n", HX2)
ns = {"__name__": "dx_check"}
sys.argv = ["13", sav, outdir]
exec(compile(defs, "13_tc11_benchmark.py[defs, patched]", "exec"), ns)
df, PUB = ns["df"], ns["PUB"]
coh = df[(df.UF17 == 1) & df.CAGE.between(12, 23)].reset_index(drop=True)
w = coh.chweight.to_numpy()
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False,
            HX1=False, HX2=False)
RUNS = {"PRIMARY_recheck": {}, "HX1": {"HX1": True}, "HX2": {"HX2": True}, "HX1+HX2": {"HX1": True, "HX2": True},
        "DX1_recheck": {"DX1": True}, "DX2_recheck": {"DX2": True}}
rows = []
for rid, ov in RUNS.items():
    res, info, _ = ns["compute"](coh, w, {**BASE, **ov})
    for ind, (r, m, e) in res.items():
        if ind.startswith("NoVacc_"):
            continue
        pr = PUB[ind]
        rows.append({"run": rid, "indicator": ind, "records": r, "mothers_report": m, "either": e,
                     "pub_records": pr[0], "pub_mothers_report": pr[1], "pub_either": pr[2]})
R = pd.DataFrame(rows)
for col in ["records", "mothers_report", "either"]:
    R[f"diff_{col}"] = R[col] - R[f"pub_{col}"]
    R[f"within01_{col}"] = (R[col].round(1) - R[f"pub_{col}"]).abs() <= 0.1 + 1e-9

# unweighted counts of children affected by each historical rule (aggregate only)
c = coh
holder = c.IM6BD.notna()
e16 = c.IM16 == 1
cnts = {
    "OPV_recall_IM16yes_IM17yes_IM18eq1 (no OPV1 under HX1, OPV1 under v1.05+)": int((~holder & e16 & (c.IM17 == 1) & (c.IM18 == 1)).sum()),
    "OPV_recall_IM16yes_IM18eq8 (DK count)": int((~holder & e16 & (c.IM18 == 8)).sum()),
    "OPV_recall_IM16yes_IM18eq9 (no response)": int((~holder & e16 & (c.IM18 == 9)).sum()),
    "Penta_recall_IM20yes_IM21eq9": int((~holder & (c.IM20 == 1) & (c.IM21 == 9)).sum()),
    "PCV_recall_IM22yes_IM23eq9": int((~holder & (c.IM22 == 1) & (c.IM23 == 9)).sum()),
}
os.makedirs(outdir, exist_ok=True)
R.to_csv(os.path.join(outdir, "dx_historical_code_results.csv"), index=False)
json.dump(cnts, open(os.path.join(outdir, "dx_historical_code_counts.json"), "w"), indent=1)
pd.set_option("display.width", 250)
show = ["OPV1", "OPV2", "OPV3", "Penta1", "PCV1", "HepB0", "All1YL", "OPV3+IPV", "NoVacc"]
print(R[R.indicator.isin(show)][["run", "indicator", "records", "mothers_report", "either", "pub_records",
                                  "pub_mothers_report", "pub_either"]].round(2).to_string(index=False))
for run in R.run.unique():
    x = R[R.run == run]
    print(run, "cells within 0.1:", int(x[["within01_records", "within01_mothers_report", "within01_either"]].to_numpy().sum()), "/", 3 * len(x))
print(json.dumps(cnts, indent=1))
