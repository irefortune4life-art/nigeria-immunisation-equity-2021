"""Phase 7 Stage 2 (decision D1): national design-based SEs and 95% CIs for the TC.1.1 antigens and composite
indicators that have no CI in the Phase 6 outputs. NATIONAL ONLY; no subgroup or state estimates.

Not duplicated: Penta1, Penta3 and MCV1 (12-23 m) already have validated CIs in Phase 6 (p6_estimates.csv). They are
computed here ONLY as engine controls (must equal Phase 6 exactly) and are NOT written to the output file.
PCV3 (12-23 m) and MCV2 (24-35 m) already have validated SEs in Phase 5 (se_validation.csv, SE rounded to 4 dp, no point
estimate or CI stored). They are recomputed here to obtain the CI; the result must reproduce the Phase 5 stored SE, deff,
unweighted n and weighted n, and the published SE, before it is accepted.

Engine: the Phase 6 functions (estimate, zvec, psu_totals, var_of; strata = stratum, PSU = PSU, weight = chweight,
Taylor linearisation, WR, no FPC, logit CI with t(design df)) are loaded unchanged from
scripts/20_phase6_formal_estimates.py (definitions only); vaccination evidence = original Phase 4 evidence()
(all sensitivity switches off) via that file. Indicator construction copies compute() in 13_tc11_benchmark.py and
16_phase5_cohort_24_35.py; every point estimate must equal the stored Phase 4 / Phase 5 value to 1e-9.

Usage: python -I 22a_phase7_national_antigen_estimates.py <project_dir> <out_dir>
Writes aggregates only: <out_dir>/p7_national_antigen_estimates.csv and p7_national_antigen_validation.json
"""
import json
import os
import sys

import numpy as np
import pandas as pd

proj, outdir = sys.argv[1:3]
scripts = os.path.join(proj, "scripts")
sav = os.path.join(proj, "data_working", "mics_2021", "Nigeria MICS6 SPSS Datasets", "ch.sav")
src = open(os.path.join(scripts, "20_phase6_formal_estimates.py"), encoding="utf-8").read()
ns = {"__name__": "p7_22a"}
sys.argv = ["20", scripts, sav, os.path.join(proj, "outputs", "phase5"), os.path.join(proj, "outputs", "phase4"), outdir]
exec(compile(src[:src.index("COH = {")], "20_phase6_formal_estimates.py[defs]", "exec"), ns)
df, evidence, estimate, BASE = ns["df"], ns["evidence"], ns["estimate"], ns["BASE"]
assert not any(BASE.values())

SINGLE = ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HepB0", "Penta1", "Penta2", "Penta3",
          "PCV1", "PCV2", "PCV3", "MCV1", "YF", "MenA"]


def vectors(c, cohort):
    card, rec, holder = evidence(c, BASE)
    either = {d: card[d] | rec[d] for d in card}
    v = {d: either[d] for d in SINGLE}
    if cohort == "24-35 m":
        v["MCV2"] = either["MCV2"]
    v["OPV3+IPV"] = either["OPV3"] & either["IPV"]
    v["Basic"] = np.logical_and.reduce([either[x] for x in ["BCG", "OPV3", "Penta3", "MCV1"]])
    if cohort == "12-23 m":   # All 1YL, 13_tc11_benchmark.py (F1b False -> includes OPV0, HepB0)
        v["All1YL"] = np.logical_and.reduce([either[x] for x in ["BCG", "OPV3", "IPV", "Penta3", "PCV3", "YF", "MenA", "MCV1", "OPV0", "HepB0"]])
        anyl = SINGLE
    else:                     # All antigens 24-35 m, 16_phase5_cohort_24_35.py (all_birth True)
        v["AllAntigens"] = np.logical_and.reduce([either[x] for x in ["BCG", "OPV3", "IPV", "Penta3", "PCV3", "YF", "MenA", "MCV2", "OPV0", "HepB0"]])
        anyl = SINGLE
    v["NoVacc"] = ~np.logical_or.reduce([either[x] for x in anyl])
    return v


EXPORT = {"12-23 m": ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "OPV3+IPV", "HepB0", "Penta2", "PCV1", "PCV2", "PCV3",
                      "YF", "MenA", "Basic", "All1YL", "NoVacc"],
          "24-35 m": ["MCV2", "AllAntigens"]}
CONTROLS = ["Penta1", "Penta3", "MCV1"]
COH = {"12-23 m": (12, 23), "24-35 m": (24, 35)}
rows, controls = [], []
for coh, (lo, hi) in COH.items():
    c = df[(df.UF17 == 1) & df.CAGE.between(lo, hi)].reset_index(drop=True)
    dfree = c.PSU.nunique() - c.stratum.nunique()
    v = vectors(c, coh)
    allm = np.ones(len(c), bool)
    none = np.zeros(len(c), bool)
    for ind in EXPORT[coh] + (CONTROLS if coh == "12-23 m" else []):
        rec = estimate(c, v[ind], allm, none, dfree)
        rec.update({"cohort": coh, "indicator_code": ind})
        (controls if ind in CONTROLS else rows).append(rec)
R = pd.DataFrame(rows)
# unknown status was not defined/approved for these indicators: blank rather than a misleading 0
R["unknown_status_n"] = np.nan
R["unknown_status_weighted_pct_of_denominator"] = np.nan
R["unknown_status_assessed"] = False

# ---------------- validation ----------------
V = {}
p4 = pd.read_csv(os.path.join(proj, "outputs", "phase4", "tc11_results.csv"))
p4 = p4[p4.run == "PRIMARY"].set_index("indicator").either
p5 = pd.read_csv(os.path.join(proj, "outputs", "phase5", "tc11_24_35_results.csv"))
p5 = p5[p5.run == "PRIMARY_24_35"].set_index("indicator").either
pt = []
for _, r in R.iterrows():
    ref = p4[r.indicator_code] if r.cohort == "12-23 m" else p5[r.indicator_code]
    pt.append({"cohort": r.cohort, "indicator": r.indicator_code, "estimate": r.estimate_pct, "stored_point_estimate": ref,
               "abs_diff": abs(r.estimate_pct - ref)})
PT = pd.DataFrame(pt)
V["point_estimates_equal_phase4_phase5"] = {"checked": len(PT), "max_abs_diff": float(PT.abs_diff.max()),
                                            "all_within_1e-9": bool((PT.abs_diff < 1e-9).all())}
p6 = pd.read_csv(os.path.join(proj, "outputs", "phase6", "formal", "p6_estimates.csv"), keep_default_na=False, na_values=[""])
p6 = p6[p6.dimension == "National"].set_index("indicator")
cmap = {"Penta1": "Penta1 coverage", "Penta3": "Penta3 coverage", "MCV1": "MCV1 coverage"}
cc = []
for r in controls:
    ref = p6.loc[cmap[r["indicator_code"]]]
    cc.append({"indicator": r["indicator_code"], **{k: float(abs(r[k] - ref[k])) for k in
               ["estimate_pct", "se_pp", "ci95_lower_pct", "ci95_upper_pct", "weighted_denominator", "deff"]},
               "n_equal": r["unweighted_n"] == ref.unweighted_n})
V["engine_controls_vs_phase6"] = cc
V["engine_controls_identical"] = bool(all(max(x[k] for k in ["estimate_pct", "se_pp", "ci95_lower_pct", "ci95_upper_pct",
                                                              "weighted_denominator", "deff"]) < 1e-9 and x["n_equal"] for x in cc))
se5 = pd.read_csv(os.path.join(proj, "outputs", "phase5", "se_validation.csv"))
se5 = se5[se5.se_table == 1].set_index("indicator")
chk = []
for ind, tc in [("PCV3", "TC.6"), ("MCV2", "TC.10")]:
    r = R[R.indicator_code == ind].iloc[0]
    s = se5.loc[tc]
    chk.append({"indicator": ind, "table": tc, "se_full": r.se_pp / 100, "se_rounded_4dp": round(r.se_pp / 100, 4),
                "phase5_stored_se": float(s.se), "se_equal_phase5_at_4dp": round(r.se_pp / 100, 4) == round(float(s.se), 4),
                "published_se": float(s.pub_se), "se_equal_published_at_3dp": round(r.se_pp / 100, 3) == round(float(s.pub_se), 3),
                "deff_3dp": round(r.deff, 3), "phase5_deff": float(s.deff), "deff_equal_phase5": round(r.deff, 3) == float(s.deff),
                "unweighted_n": int(r.unweighted_n), "phase5_unw_n": int(s.unw_n), "published_unw_n": int(s.pub_unw_n),
                "weighted_n_rounded": int(round(r.weighted_denominator)), "phase5_w_n": int(s.w_n)})
V["phase5_validated_se_reproduced"] = chk
V["phase5_validated_se_all_ok"] = bool(all(x["se_equal_phase5_at_4dp"] and x["se_equal_published_at_3dp"] and x["deff_equal_phase5"]
                                           and x["unweighted_n"] == x["phase5_unw_n"] == x["published_unw_n"]
                                           and x["weighted_n_rounded"] == x["phase5_w_n"] for x in chk))
ok = R.dropna(subset=["estimate_pct"])
V["ci_checks"] = {"rows": len(R), "with_ci": int(R.ci95_lower_pct.notna().sum()),
                  "lower<=est<=upper": bool(((ok.ci95_lower_pct <= ok.estimate_pct) & (ok.estimate_pct <= ok.ci95_upper_pct)).all()),
                  "within_0_100": bool(((ok.ci95_lower_pct >= 0) & (ok.ci95_upper_pct <= 100)).all()),
                  "se_positive": bool((ok.se_pp > 0).all()),
                  "denominators": R.groupby("cohort").weighted_denominator.agg(["min", "max"]).round(4).to_dict("index"),
                  "n": R.groupby("cohort").unweighted_n.agg(["min", "max"]).to_dict("index")}
V["flags"] = R[R["flags"] != ""][["indicator_code", "flags"]].to_dict("records")
V["ALL_PASS"] = bool(V["point_estimates_equal_phase4_phase5"]["all_within_1e-9"] and V["engine_controls_identical"]
                     and V["phase5_validated_se_all_ok"] and V["ci_checks"]["lower<=est<=upper"] and V["ci_checks"]["within_0_100"])
os.makedirs(outdir, exist_ok=True)
cols = ["cohort", "indicator_code"] + [k for k in R.columns if k not in ("cohort", "indicator_code")]
if V["ALL_PASS"]:
    R[cols].to_csv(os.path.join(outdir, "p7_national_antigen_estimates.csv"), index=False)
json.dump(V, open(os.path.join(outdir, "p7_national_antigen_validation.json"), "w"), indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(V, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))[:1400])
print(R[cols[:2] + ["unweighted_n", "weighted_denominator", "estimate_pct", "se_pp", "ci95_lower_pct", "ci95_upper_pct", "deff", "flags"]].round(3).to_string())
