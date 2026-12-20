"""Phase 5 Part B: validate the 24-35-month cohort against TC.1.1 (right half, crude columns).

Uses the ORIGINAL Phase 4 coding specification: evidence() is loaded unchanged from
13_tc11_benchmark.py (definitions only; script 13 and its outputs are not run or modified).
Adds only indicators needed for this cohort: MCV2 and "All antigens" (note G + OPV0/HepB0 per report p.171).
Writes aggregates only.

Usage: python -I 16_phase5_cohort_24_35.py <scripts_dir> <ch.sav> <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

scripts_dir, sav, outdir = sys.argv[1:4]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
ns = {"__name__": "phase5_b"}
sys.argv = ["13", sav, outdir]
exec(compile(src[:src.index("BASE = dict(")], "13_tc11_benchmark.py[defs]", "exec"), ns)
df, evidence = ns["df"], ns["evidence"]
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)

# Published TC.1.1, children 24-35 months (report PDF p.187): records, mother's report, either
PUB = {"BCG": (45.8, 29.4, 75.3), "OPV0": (43.5, 26.8, 70.4), "OPV1": (45.4, 37.9, 83.3), "OPV2": (43.6, 26.6, 70.2),
       "OPV3": (41.5, 13.6, 55.1), "IPV": (39.3, 26.8, 66.2), "OPV3+IPV": (39.1, 7.9, 46.9),
       "HepB0": (41.5, 26.4, 67.9), "Penta1": (45.3, 27.0, 72.3), "Penta2": (43.6, 23.1, 66.8),
       "Penta3": (41.2, 16.6, 57.9), "PCV1": (45.3, 24.8, 70.1), "PCV2": (43.5, 20.2, 63.7),
       "PCV3": (41.3, 12.8, 54.1), "MCV1": (37.8, 35.5, 73.2), "MCV2": (18.6, 18.9, 37.5),
       "YF": (36.9, 36.0, 72.9), "MenA": (32.3, 36.1, 68.4), "Basic": (36.6, 5.5, 44.0),
       "AllAntigens": (15.9, 2.2, 20.6), "NoVacc": (0.4, 13.0, 13.0)}
PUB_N = (2877, 3223, 6100)
SINGLE = ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HepB0", "Penta1", "Penta2", "Penta3",
          "PCV1", "PCV2", "PCV3", "MCV1", "MCV2", "YF", "MenA"]


def compute(c, w, all_birth=True):
    card, rec, holder = evidence(c, BASE)
    either = {d: card[d] | rec[d] for d in card}
    W = w.sum()
    out = {}

    def put(name, r, m, e):
        out[name] = (100 * w[r].sum() / W, 100 * w[m].sum() / W, 100 * w[e].sum() / W)

    for d in SINGLE:
        put(d, card[d], either[d] & ~card[d], either[d])

    def combo(lst):
        return (np.logical_and.reduce([card[x] for x in lst]),
                np.logical_and.reduce([rec[x] & ~card[x] for x in lst]),
                np.logical_and.reduce([either[x] for x in lst]))
    put("OPV3+IPV", *combo(["OPV3", "IPV"]))
    put("Basic", *combo(["BCG", "OPV3", "Penta3", "MCV1"]))
    allant = ["BCG", "OPV3", "IPV", "Penta3", "PCV3", "YF", "MenA", "MCV2"] + (["OPV0", "HepB0"] if all_birth else [])
    put("AllAntigens", *combo(allant))
    anyl = [d for d in SINGLE if d != "MCV2"]
    none = ~np.logical_or.reduce([either[x] for x in anyl])
    put("NoVacc", none & holder, none & ~holder, none)
    cardany = np.logical_or.reduce([card[x] for x in anyl])
    pubholder = c.IM5.isin([1, 2, 3]).to_numpy() | (holder & cardany)
    info = {"unweighted_N": int(len(c)), "weighted_N": float(W), "positive_weight": int((w > 0).sum()),
            "zero_weight": int((w == 0).sum()), "negative_weight": int((w < 0).sum()),
            "missing_weight": int(np.isnan(w).sum()),
            "weighted_holders_IM5_1to3_or_card_evidence": float(w[pubholder].sum()),
            "weighted_nonholders_complement": float(w[~pubholder].sum()),
            "weighted_holders_IM6_grid": float(w[holder].sum())}
    return out, info


done = df.UF17 == 1
age_checks = {
    "completed_CAGE_24_35": int((done & df.CAGE.between(24, 35)).sum()),
    "completed_CAGE_11_eq_3": int((done & (df.CAGE_11 == 3)).sum()),
    "CAGE_24_35_but_UB2_not_0_3 (IM module not asked)": int((done & df.CAGE.between(24, 35) & ~df.UB2.between(0, 3)).sum()),
    "CAGE_24_35_IM_module_blank (IM2 missing)": int((done & df.CAGE.between(24, 35) & df.IM2.isna()).sum()),
    "CAGE_12_23_but_UB2_not_0_3": int((done & df.CAGE.between(12, 23) & ~df.UB2.between(0, 3)).sum()),
    "CAGE_24_35_weighted_with_IM2_missing": float(df.chweight[done & df.CAGE.between(24, 35) & df.IM2.isna()].sum()),
    "all_rows_CAGE_24_35_any_UF17": int(df.CAGE.between(24, 35).sum()),
}
coh = df[done & df.CAGE.between(24, 35)].reset_index(drop=True)
rows, meta = [], {"age_checks": age_checks}
runs = [("PRIMARY_24_35", "chweight", coh, True),
        ("AllAntigens_without_birth_doses", "chweight", coh, False),
        ("chweightMICS_MICSonly", "chweightMICS", coh[coh.survey == 0].reset_index(drop=True), True),
        ("unweighted", None, coh, True)]
for rid, wv, c, ab in runs:
    w = np.ones(len(c)) if wv is None else c[wv].to_numpy(dtype=float)
    res, info = compute(c, w, ab)
    meta[rid] = {"weight": wv or "unweighted", **info}
    for ind, (r, m, e) in res.items():
        p = PUB[ind]
        rows.append({"run": rid, "indicator": ind, "records": r, "mothers_report": m, "either": e,
                     "pub_records": p[0], "pub_mothers_report": p[1], "pub_either": p[2]})
R = pd.DataFrame(rows)
for col in ["records", "mothers_report", "either"]:
    R[f"diff_{col}"] = R[col] - R[f"pub_{col}"]
    R[f"within01_{col}"] = (R[col].round(1) - R[f"pub_{col}"]).abs() <= 0.1 + 1e-9
os.makedirs(outdir, exist_ok=True)
R.to_csv(os.path.join(outdir, "tc11_24_35_results.csv"), index=False)
json.dump(meta, open(os.path.join(outdir, "tc11_24_35_meta.json"), "w"), indent=1, default=float)
pd.set_option("display.width", 250)
print(json.dumps(meta, indent=1, default=lambda x: round(float(x), 2))[:2500])
for run in R.run.unique():
    x = R[R.run == run]
    n_ok = int(x[["within01_records", "within01_mothers_report", "within01_either"]].to_numpy().sum())
    print(f"{run}: cells within 0.1 = {n_ok}/{3 * len(x)}; max |diff| = {x[['diff_records', 'diff_mothers_report', 'diff_either']].abs().to_numpy().max():.2f}")
print(R[R.run == "PRIMARY_24_35"][["indicator", "records", "pub_records", "mothers_report", "pub_mothers_report",
                                   "either", "pub_either"]].round(2).to_string(index=False))
