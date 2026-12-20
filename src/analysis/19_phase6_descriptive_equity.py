"""Phase 6: descriptive equity analysis, children 12-23 months (MICS-NICS 2021, combined sample).

Approved specification (2026-12-14):
- Vaccination evidence: ORIGINAL Phase 4 rules, evidence() loaded unchanged from 13_tc11_benchmark.py.
- Zero-dose (#16): no Penta1 evidence, 12-23 m, DK/NR counted as not vaccinated, chweight, all cohort children.
  Sensitivities: S1 = unknown-status children excluded; S2 = 24-35 m.
- State reporting policy (#43): CI + n with every estimate; no ranking; suppression n<25; parentheses n 25-49;
  flags RSE>30% and Kish n_eff<50; no state x subgroup tables.
Variance: Taylor linearisation, strata=stratum, PSU=PSU, weight=chweight, WR, no FPC; domain estimation keeping
all PSUs (validated against all 138 published SEs in Phase 5). CIs: logit with design df (primary) and r +/- 2SE
(report convention). Outputs are aggregates only; states are listed in code order (alphabetical, FCT last).

Usage: python -I 19_phase6_descriptive_equity.py <scripts_dir> <ch.sav> <phase5_dir> <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyreadstat
from scipy import stats

scripts_dir, sav, p5dir, outdir = sys.argv[1:5]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
ns = {"__name__": "phase6"}
sys.argv = ["13", sav, outdir]
exec(compile(src[:src.index("BASE = dict(")], "13_tc11_benchmark.py[defs]", "exec"), ns)
df, evidence = ns["df"], ns["evidence"]
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)
_, meta = pyreadstat.read_sav(sav, metadataonly=True)
LAB = meta.variable_value_labels

done = df.UF17 == 1
COH = {"12_23": df[done & df.CAGE.between(12, 23)].reset_index(drop=True),
       "24_35": df[done & df.CAGE.between(24, 35)].reset_index(drop=True)}


def classify(c):
    card, rec, holder = evidence(c, BASE)
    e = {d: card[d] | rec[d] for d in ("Penta1", "Penta3", "MCV1")}
    nh = ~holder
    im9, im11, im20 = c.IM9, c.IM11, c.IM20
    unk = (holder & ~e["Penta1"] & ~im9.isin([1, 2]).to_numpy()) \
        | (nh & (im11 == 8).fillna(False).to_numpy()) \
        | (nh & ~im11.isin([1, 2, 8]).to_numpy()) \
        | (nh & (im11 == 1).fillna(False).to_numpy() & (im20 == 8).fillna(False).to_numpy()) \
        | (nh & (im11 == 1).fillna(False).to_numpy() & ~im20.isin([1, 2, 8]).to_numpy())
    return e, unk


def zvec(y, w, d):
    wd = w * d
    W = wd.sum()
    r = (wd * y).sum() / W
    return r, wd * (y - r) / W


def var_of(z, strata, psu):
    t = pd.DataFrame({"h": strata, "psu": psu, "z": z}).groupby(["h", "psu"]).z.sum().reset_index()
    v = 0.0
    for _, g in t.groupby("h"):
        n_h = len(g)
        if n_h > 1:
            v += n_h / (n_h - 1) * ((g.z - g.z.mean()) ** 2).sum()
    return v


def logit_ci(p, se, dfree):
    tq = stats.t.ppf(0.975, dfree)
    if 0 < p < 1:
        s = se / (p * (1 - p))
        lo, hi = np.log(p / (1 - p)) - tq * s, np.log(p / (1 - p)) + tq * s
        return 1 / (1 + np.exp(-lo)), 1 / (1 + np.exp(-hi)), "logit"
    return np.nan, np.nan, "not computable (p = 0 or 1)"


def estimate(c, y, d, dfree):
    w = c.chweight.to_numpy(float)
    d = d.astype(float)
    n = int(d.sum())
    if n == 0:
        return None
    r, z = zvec(y.astype(float), w, d)
    v = var_of(z, c.stratum.to_numpy(), c.PSU.to_numpy())
    se = np.sqrt(v)
    wd = w[d > 0]
    neff = wd.sum() ** 2 / (wd ** 2).sum()
    lo, hi, method = logit_ci(r, se, dfree)
    deff = v / (r * (1 - r) / (n - 1)) if 0 < r < 1 and n > 1 else np.nan
    rse = se / r if r > 0 else np.nan
    flags = []
    if n < 25:
        flags.append("SUPPRESSED n<25")
    elif n < 50:
        flags.append("( ) n 25-49")
    if not np.isnan(rse) and rse > 0.30:
        flags.append("RSE>30%")
    if neff < 50:
        flags.append("Kish n_eff<50")
    rec = {"unweighted_n": n, "weighted_n": round(float(wd.sum()), 1), "kish_n_eff": round(float(neff), 1),
           "pct": 100 * r, "se_pp": 100 * se, "ci95_lo_logit": 100 * lo, "ci95_hi_logit": 100 * hi, "ci_method": method,
           "ci_lo_r_minus_2se": 100 * (r - 2 * se), "ci_hi_r_plus_2se": 100 * (r + 2 * se),
           "rse_pct": 100 * rse if not np.isnan(rse) else np.nan, "deff": deff, "design_df": dfree,
           "flags": "; ".join(flags)}
    if n < 25:
        for k in ["pct", "se_pp", "ci95_lo_logit", "ci95_hi_logit", "ci_lo_r_minus_2se", "ci_hi_r_plus_2se", "rse_pct", "deff"]:
            rec[k] = np.nan
    return rec


def domains(c):
    """(dimension, code, label, mask, design df) for every reporting domain. No state x subgroup domains."""
    s, p = c.stratum, c.PSU
    df_all = p.nunique() - s.nunique()
    out = [("National", 0, "Nigeria", np.ones(len(c), bool), df_all)]
    for code in sorted(c.zone.dropna().unique()):
        m = (c.zone == code).to_numpy()
        out.append(("Zone", int(code), LAB["zone"][code], m, p[m].nunique() - s[m].nunique()))
    for code in (1, 2):
        out.append(("Area", code, LAB["HH6"][code], (c.HH6 == code).to_numpy(), df_all))
    for code in range(1, 6):
        out.append(("Wealth quintile", code, LAB["windex5"][code], (c.windex5 == code).to_numpy(), df_all))
    for code in range(0, 5):
        out.append(("Mother's education", code, ("No education" if code == 0 else LAB["melevel"][code]), (c.melevel == code).to_numpy(), df_all))
    for code in sorted(c.HH7.unique()):
        m = (c.HH7 == code).to_numpy()
        out.append(("State", int(code), LAB["HH7"][code].title().replace("Fct", "FCT"), m, p[m].nunique() - 1))
    return out


rows, comp, gaps = [], [], []
c = COH["12_23"]
e, unk = classify(c)
p1, p3, m1 = e["Penta1"], e["Penta3"], e["MCV1"]
# Original spec gives later-dose credit from card DATES only; a probe-recalled ("66") Penta3 with Penta1 = "00"
# therefore yields Penta3 without Penta1 (1 child, 12-23 m; see 19a). Classification is NOT changed: the child is
# zero-dose; the mutually exclusive categories give zero-dose priority, and the count is recorded in the checks.
p3_without_p1 = p3 & ~p1
IND = {"Penta1": (p1, None), "Penta3": (p3, None), "MCV1": (m1, None), "Zero-dose (no Penta1)": (~p1, None),
       "Penta1-Penta3 dropout (among Penta1 recipients)": (~p3, p1),
       "S1 zero-dose, unknown status excluded": (~p1, ~unk)}
for dim, code, lab, m, dfree in domains(c):
    for ind, (y, restrict) in IND.items():
        d = m & (restrict if restrict is not None else True)
        rec = estimate(c, y, d, dfree)
        rows.append({"cohort": "12-23 m", "dimension": dim, "code": code, "domain": lab, "indicator": ind, **rec})
    # mutually exclusive categories (sum to 100 within the domain)
    for cat, y in [("Zero-dose", ~p1), ("Penta1, no Penta3", p1 & ~p3), ("Penta1 and Penta3", p1 & p3), ("Unknown status (part of zero-dose)", unk)]:
        rec = estimate(c, y, m, dfree)
        comp.append({"dimension": dim, "code": code, "domain": lab, "category": cat,
                     **{k: rec[k] for k in ["unweighted_n", "pct", "se_pp", "ci95_lo_logit", "ci95_hi_logit", "flags"]}})

# S2: zero-dose at 24-35 m (national, zone, area, wealth, education; states too, same policy)
c24 = COH["24_35"]
e24, unk24 = classify(c24)
for dim, code, lab, m, dfree in domains(c24):
    rec = estimate(c24, ~e24["Penta1"], m, dfree)
    rows.append({"cohort": "24-35 m", "dimension": dim, "code": code, "domain": lab, "indicator": "S2 zero-dose (no Penta1)", **rec})

# ---- equity gaps (difference and ratio) with joint linearisation; national dimensions only ----
w = c.chweight.to_numpy(float)
S, P = c.stratum.to_numpy(), c.PSU.to_numpy()
df_all = c.PSU.nunique() - c.stratum.nunique()
tq = stats.t.ppf(0.975, df_all)
PAIRS = [("Wealth: poorest vs richest", (c.windex5 == 1).to_numpy(), (c.windex5 == 5).to_numpy()),
         ("Mother's education: none vs higher", (c.melevel == 0).to_numpy(), (c.melevel == 4).to_numpy()),
         ("Area: rural vs urban", (c.HH6 == 2).to_numpy(), (c.HH6 == 1).to_numpy())]
for ind, (y, restrict) in IND.items():
    if ind.startswith("S1"):
        continue
    for name, a, b in PAIRS:
        da = (a & (restrict if restrict is not None else True)).astype(float)
        db = (b & (restrict if restrict is not None else True)).astype(float)
        ra, za = zvec(y.astype(float), w, da)
        rb, zb = zvec(y.astype(float), w, db)
        sd = np.sqrt(var_of(za - zb, S, P))
        g = {"indicator": ind, "comparison": name, "group_a_pct": 100 * ra, "group_b_pct": 100 * rb,
             "difference_pp_a_minus_b": 100 * (ra - rb), "diff_se_pp": 100 * sd,
             "diff_ci95_lo": 100 * (ra - rb - tq * sd), "diff_ci95_hi": 100 * (ra - rb + tq * sd),
             "diff_p_value": 2 * stats.t.sf(abs((ra - rb) / sd), df_all), "design_df": df_all}
        if ra > 0 and rb > 0:
            sl = np.sqrt(var_of(za / ra - zb / rb, S, P))
            g.update({"ratio_a_over_b": ra / rb, "ratio_ci95_lo": np.exp(np.log(ra / rb) - tq * sl),
                      "ratio_ci95_hi": np.exp(np.log(ra / rb) + tq * sl)})
        gaps.append(g)

R, C, G = pd.DataFrame(rows), pd.DataFrame(comp), pd.DataFrame(gaps)

# ---- consistency checks against validated Phase 4/5 results ----
checks = {}
nat = R[(R.dimension == "National") & (R.cohort == "12-23 m")].set_index("indicator").pct
checks["national_Penta1_vs_published_70.3"] = round(nat["Penta1"], 3)
checks["zero_dose_equals_100_minus_Penta1_all_domains"] = bool(np.allclose(
    R[R.indicator == "Zero-dose (no Penta1)"].pct.to_numpy(), 100 - R[R.indicator == "Penta1"].pct.to_numpy(), equal_nan=True))
cs = C.pivot_table(index=["dimension", "code"], columns="category", values="pct")
checks["categories_sum_to_100_max_abs_error"] = float((cs[["Zero-dose", "Penta1, no Penta3", "Penta1 and Penta3"]].sum(axis=1) - 100).abs().max())
# Penta3 SEs vs Phase 5 validated implementation (TC.3 = DTP3), by domain
sev = pd.read_csv(os.path.join(p5dir, "se_validation.csv"))
sev = sev[sev.indicator == "TC.3"].reset_index(drop=True)
mine = R[(R.cohort == "12-23 m") & (R.indicator == "Penta3") & R.dimension.isin(["National", "Area", "Zone", "State"])]
order = pd.concat([mine[mine.dimension == "National"], mine[mine.dimension == "Area"],
                   mine[mine.dimension == "Zone"], mine[mine.dimension == "State"]])
checks["Penta3_SE_vs_phase5_validated_max_abs_diff"] = float((order.se_pp.to_numpy() / 100 - sev.se.to_numpy()).__abs__().max())
checks["Penta3_n_vs_published_all_match"] = bool((order.unweighted_n.to_numpy() == sev.pub_unw_n.to_numpy()).all())
# background cells vs Phase 5 reproduction of TC.1.2 (our value = published + diff)
tc = pd.read_csv(os.path.join(p5dir, "tc12_background_reproduction_diffs.csv"))
GMAP = {"Area": "Area", "Zone": "Zone", "Wealth quintile": "Wealth", "Mother's education": "Mother's education"}
mism = 0
tested = 0
for _, t in tc[tc.group.isin(GMAP.values()) & tc.indicator.isin(["Penta1", "Penta3", "MCV1"])].iterrows():
    dim = [k for k, v in GMAP.items() if v == t.group][0]
    x = R[(R.cohort == "12-23 m") & (R.dimension == dim) & (R.indicator == t.indicator) & (R.unweighted_n == t.unweighted_n)]
    tested += 1
    if len(x) != 1 or abs(x.pct.iloc[0] - (t.published + t.diff_pp)) > 0.002:
        mism += 1
checks["TC12_background_cells_tested"] = tested
checks["TC12_background_cells_inconsistent_with_phase5"] = mism
checks["Penta3_without_Penta1_unweighted_n"] = int(p3_without_p1.sum())
checks["Penta3_without_Penta1_weighted_pct"] = round(100 * float(w[p3_without_p1].sum() / w.sum()), 4)
checks["unknown_status_12_23_unweighted"] = int(unk.sum())

os.makedirs(outdir, exist_ok=True)
R.round(4).to_csv(os.path.join(outdir, "equity_estimates.csv"), index=False)
C.round(4).to_csv(os.path.join(outdir, "dtp_categories.csv"), index=False)
G.round(5).to_csv(os.path.join(outdir, "equity_gaps.csv"), index=False)
json.dump(checks, open(os.path.join(outdir, "phase6_checks.json"), "w"), indent=2)
print(json.dumps(checks, indent=2))
print("rows", len(R), "| flagged", int((R["flags"] != "").sum()), "| suppressed", int(R["flags"].str.contains("SUPPRESSED").sum()))
