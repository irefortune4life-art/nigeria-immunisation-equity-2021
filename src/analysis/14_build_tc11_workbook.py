"""Build MICS_TC11_BENCHMARK_RESULTS.xlsx from outputs/phase4 (aggregates only).

Usage: python -I 14_build_tc11_workbook.py <project_root>
"""
import json
import os
import sys

import pandas as pd

root = sys.argv[1]
P = os.path.join(root, "outputs", "phase4")
R = pd.read_csv(os.path.join(P, "tc11_results.csv"))
M = json.load(open(os.path.join(P, "tc11_run_meta.json")))
REQ = ["BCG", "Penta1", "Penta2", "Penta3", "MCV1", "PCV3", "OPV3"]
COLS = ["records", "mothers_report", "either"]
CORE = [i for i in R.indicator.unique() if not i.startswith("NoVacc_")]
DESC = {"PRIMARY": "Pre-declared primary specification (MICS_TC11_CODING_SPECIFICATION.md)",
        "K1b": "Card day 99 = no evidence", "K2b": "Recall count DK/NR: no recall dose credited",
        "O1b": "OPV recall count: birth dose NOT subtracted", "L1b": "Recall-hole filling on cards (vcqiR 2023)",
        "C1b": "No campaign credit (diagnostic)", "H1b": "HepB0 card date removed if EQUAL to Penta1 (incomplete statement of mics2vcqi rule)",
        "F1b": "All 1YL list without OPV0/HepB0",
        "DX1": "POST-HOC: OPV1 from recall only if polio count unknown (pre-2023 mics2vcqi behaviour)",
        "DX2": "POST-HOC: HepB0 card date removed if on or after Penta1 (full mics2vcqi v1.07 rule, lines 890-927)",
        "DX1+DX2": "POST-HOC: DX1 and DX2 together",
        "W1b": "chweightMICS, MICS-only sample", "W1c": "Unweighted, combined sample", "W1d": "chweight, MICS-only sample"}


def within(x, c):
    return (x[c].round(1) - x[f"pub_{c}"]).abs() <= 0.1 + 1e-9


summ = []
for run in R.run.unique():
    x = R[(R.run == run) & R.indicator.isin(CORE)]
    rq = x[x.indicator.isin(REQ)]
    d = pd.concat([x[f"diff_{c}"] for c in COLS]).abs()
    summ.append({"run": run, "description": DESC.get(run, ""), "weight": x.weight.iloc[0], "sample": x["sample"].iloc[0],
                 "required 7 (Either) within 0.1": int(within(rq, "either").sum()),
                 "required 7 max |diff| Either": round(rq.diff_either.abs().max(), 3),
                 "all cells within 0.1": int(sum(within(x, c).sum() for c in COLS)), "cells": 3 * len(x),
                 "mean |diff| all cells": round(d.mean(), 3), "max |diff| all cells": round(d.max(), 3)})
summ = pd.DataFrame(summ)

prim = R[R.run == "PRIMARY"].copy()
for c in COLS:
    prim[f"within01_{c}"] = within(prim, c)

wv = []
for run in ["PRIMARY", "W1b", "W1c", "W1d"]:
    m = M[run]
    x = R[(R.run == run) & R.indicator.isin(REQ)]
    for _, r in x.iterrows():
        wv.append({"run": run, "weight": r.weight, "sample": r["sample"], "eligible unweighted n": m["unweighted_N"],
                   "positive weight": m["positive_weight"], "zero weight": m["zero_weight"], "missing weight": m["missing_weight"],
                   "weighted denominator": round(m["weighted_N"], 2), "indicator": r.indicator,
                   "weighted numerator (Either)": round(r.either * m["weighted_N"] / 100, 2),
                   "estimate % (Either)": round(r.either, 3), "published %": r.pub_either,
                   "difference (pp)": round(r.diff_either, 3), "within 0.1 after rounding": bool(within(pd.DataFrame([r]), "either").iloc[0])})
counts = pd.DataFrame([{"run": k, **{kk: (round(v, 2) if isinstance(v, float) else v) for kk, v in m.items()
                                     if kk not in ("options", "weighted_numerators")}} for k, m in M.items()])
counts["published Number of children (records / mother / total)"] = "3,163 / 2,489 / 5,652 (weighted)"

with pd.ExcelWriter(os.path.join(root, "MICS_TC11_BENCHMARK_RESULTS.xlsx")) as xw:
    pd.DataFrame({"README": [
        "Phase 4 benchmark: Table TC.1.1, children 12-23 months, crude columns (Vaccination records / Mother's report / Either). Built 2026-12-14.",
        "Published values: Survey Findings Report 2021, PDF p.187. All percentages are of the full weighted cohort (records + mother's report = either for single doses).",
        "Specification: MICS_TC11_CODING_SPECIFICATION.md; rules: MICS_IMMUNISATION_CLEANING_RULES.md. Code: scripts/13_tc11_benchmark.py, 14_build_tc11_workbook.py.",
        "PRIMARY was fixed before calculation and is not changed. Runs DX1, DX2, DX1+DX2 are POST-HOC diagnostics added after seeing results; they locate causes, they are not the adopted specification.",
        "Tolerance: estimate rounded to 1 decimal within 0.1 pp of the published value.",
        "Aggregates only - no microdata. 'Published Number of children 5,652' is a weighted count; the unweighted cohort is 5,582."]}).to_excel(xw, sheet_name="README", index=False)
    prim.drop(columns=["run"]).round(3).to_excel(xw, sheet_name="Primary_vs_published", index=False)
    pd.DataFrame(wv).to_excel(xw, sheet_name="Weight_validation", index=False)
    summ.to_excel(xw, sheet_name="Run_summary", index=False)
    R.round(3).to_excel(xw, sheet_name="All_runs", index=False)
    counts.to_excel(xw, sheet_name="Sample_and_column_counts", index=False)
    if "weighted_numerators" in M["PRIMARY"]:
        pd.DataFrame([{"dose": k, **v} for k, v in M["PRIMARY"]["weighted_numerators"].items()]).round(2).to_excel(
            xw, sheet_name="Primary_weighted_numerators", index=False)
print(summ.to_string(index=False))
