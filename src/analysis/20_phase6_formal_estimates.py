"""Phase 6 (formal execution order): descriptive immunisation equity estimates, Nigeria MICS-NICS 2021.

Specification (approved; nothing here changes it):
- Vaccination evidence: ORIGINAL Phase 4 rules -> evidence() loaded unchanged from 13_tc11_benchmark.py with all
  sensitivity switches False (HX1/HX2 = DX1/DX2 False).
- Zero-dose (#16): no Penta1 evidence, 12-23 m, DK/NR counted as not vaccinated, all cohort children.
  S1 = unknown-status children excluded (numerator and denominator); S2 = same definition, 24-35 m.
- Dropout: Penta1->Penta3 dropout = W(Penta1 & not Penta3) / W(Penta1) x 100 (domain proportion among Penta1 recipients).
- Design: strata = stratum, PSU = PSU, weight = chweight; Taylor linearisation, with-replacement PSUs, no FPC;
  subgroups by domain estimation on the full cohort design (no subsetting that drops PSUs/strata).
- State policy (#43): CI + n + weighted denominator + flags + diagnostics; code order only; no ranking; no state x subgroup.
Outputs: aggregate CSV/JSON in <out_dir>; Excel workbooks are built by 20b. No row-level data are written.

Usage: python -I 20_phase6_formal_estimates.py <scripts_dir> <ch.sav> <phase5_dir> <phase4_dir> <out_dir>
"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd
import pyreadstat
from scipy import stats

scripts_dir, sav, p5dir, p4dir, outdir = sys.argv[1:6]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
ns = {"__name__": "phase6_formal"}
sys.argv = ["13", sav, outdir]
exec(compile(src[:src.index("BASE = dict(")], "13_tc11_benchmark.py[defs]", "exec"), ns)
df, evidence = ns["df"], ns["evidence"]
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)
assert not any(BASE.values()), "primary specification must have every sensitivity switch off"
_, meta = pyreadstat.read_sav(sav, metadataonly=True)
LAB = meta.variable_value_labels
SPECIAL_STATES = {"Ebonyi", "Anambra", "Imo", "Enugu"}   # weight-concentration warning required by the order


def isin(s, vals):
    return s.isin(vals).to_numpy()


def eqv(s, v):
    return (s == v).fillna(False).to_numpy()


def classify(c):
    card, rec, holder = evidence(c, BASE)
    e = {d: card[d] | rec[d] for d in ("Penta1", "Penta3", "MCV1")}
    nh = ~holder
    im9_unk = holder & ~isin(c.IM9, [1, 2])
    im11_dk = nh & eqv(c.IM11, 8)
    im11_nr = nh & ~isin(c.IM11, [1, 2, 8])
    im11_yes = nh & eqv(c.IM11, 1)
    # Penta1 unknown status: exactly the Phase 5 / approved S1 definition
    u_p1 = (im9_unk & ~e["Penta1"]) | im11_dk | im11_nr | (im11_yes & eqv(c.IM20, 8)) | (im11_yes & ~isin(c.IM20, [1, 2, 8]))
    cnt_unknown = nh & eqv(c.IM20, 1) & ~c.IM21.between(1, 7).to_numpy()
    u_p3 = ~e["Penta3"] & (u_p1 | cnt_unknown | im9_unk)
    u_m1 = ~e["MCV1"] & (im9_unk | im11_dk | im11_nr | (im11_yes & ~isin(c.IM26, [1, 2])))
    u_do = e["Penta1"] & ~e["Penta3"] & (cnt_unknown | im9_unk)
    return e, {"p1": u_p1, "p3": u_p3, "m1": u_m1, "do": u_do}


def zvec(y, w, d):
    wd = w * d
    W = wd.sum()
    r = (wd * y).sum() / W
    return r, wd * (y - r) / W


def psu_totals(Z, strata, psu):
    """Z: n x k matrix of linearised scores -> covariance matrix (WR, stratified)."""
    t = pd.DataFrame(Z).assign(h=strata, psu=psu).groupby(["h", "psu"]).sum()
    V = np.zeros((Z.shape[1], Z.shape[1]))
    for _, g in t.groupby(level=0):
        n_h = len(g)
        if n_h > 1:
            dev = g.to_numpy() - g.to_numpy().mean(axis=0)
            V += n_h / (n_h - 1) * dev.T @ dev
    return V


def var_of(z, strata, psu):
    return float(psu_totals(z.reshape(-1, 1), strata, psu)[0, 0])


def estimate(c, y, d, unk, dfree, label_state=None):
    w = c.chweight.to_numpy(float)
    S, P = c.stratum.to_numpy(), c.PSU.to_numpy()
    d = d.astype(float)
    n = int(d.sum())
    wd = w * d
    r, z = zvec(y.astype(float), w, d)
    v = var_of(z, S, P)
    se = np.sqrt(v)
    neff = wd.sum() ** 2 / (wd ** 2).sum()
    tq = stats.t.ppf(0.975, dfree)
    if 0 < r < 1:
        s = se / (r * (1 - r))
        lo, hi = [1 / (1 + np.exp(-(np.log(r / (1 - r)) + k * tq * s))) for k in (-1, 1)]
        method = "logit, t(df)"
    else:
        lo = hi = np.nan
        method = "not computable (estimate 0 or 100%)"
    deff = v / (r * (1 - r) / (n - 1)) if 0 < r < 1 and n > 1 else np.nan
    rse = se / r if r > 0 else np.nan
    psu_w = pd.Series(wd).groupby(P).sum()
    dom_psus = int((pd.Series(d).groupby(P).sum() > 0).sum())
    flags = []
    if n < 25:
        flags.append("SUPPRESSED (n<25)")
    elif n < 50:
        flags.append("CAUTION ( ): n 25-49")
    if not np.isnan(rse) and rse > 0.30:
        flags.append("CAUTION: RSE>30%")
    if neff < 50:
        flags.append("CAUTION: Kish n_eff<50")
    warn = ""
    if label_state in SPECIAL_STATES:
        warn = (f"WEIGHT-CONCENTRATION WARNING: Kish n_eff {neff:.1f} of n {n}; largest PSU holds "
                f"{100 * psu_w.max() / wd.sum():.1f}% of the domain weight. Estimate rests on very few clusters; "
                "interpret with extreme caution and do not compare with other states.")
    rec = {"unweighted_n": n, "weighted_denominator": wd.sum(), "weighted_numerator": (wd * y).sum(),
           "estimate_pct": 100 * r, "se_pp": 100 * se, "ci95_lower_pct": 100 * lo, "ci95_upper_pct": 100 * hi,
           "ci_method": method, "ci_report_style_lower_pct": 100 * (r - 2 * se), "ci_report_style_upper_pct": 100 * (r + 2 * se),
           "rse_pct": 100 * rse if not np.isnan(rse) else np.nan, "deff": deff, "kish_n_eff": neff,
           "psus_in_domain": dom_psus, "design_df": dfree, "max_psu_weight_share_pct": 100 * psu_w.max() / wd.sum(),
           "unknown_status_n": int((unk & (d > 0)).sum()),
           "unknown_status_weighted_pct_of_denominator": 100 * (wd * unk).sum() / wd.sum(),
           "flags": "; ".join(flags), "special_warning": warn}
    if n < 25:
        for k in ["estimate_pct", "se_pp", "ci95_lower_pct", "ci95_upper_pct", "ci_report_style_lower_pct",
                  "ci_report_style_upper_pct", "rse_pct", "deff", "weighted_numerator"]:
            rec[k] = np.nan
    return rec


def domains(c):
    s, p = c.stratum, c.PSU
    d_all = p.nunique() - s.nunique()
    out = [("National", 0, "Nigeria", np.ones(len(c), bool), d_all)]
    for code in sorted(c.zone.dropna().unique()):
        m = eqv(c.zone, code)
        out.append(("Zone", int(code), LAB["zone"][code], m, p[m].nunique() - s[m].nunique()))
    for code in (1, 2):
        out.append(("Area", code, LAB["HH6"][code].title(), eqv(c.HH6, code), d_all))
    for code in range(1, 6):
        out.append(("Wealth quintile", code, LAB["windex5"][code], eqv(c.windex5, code), d_all))
    for code in (0, 1, 2, 3, 4, 9):
        lab = "No education" if code == 0 else ("Missing/DK (code 9)" if code == 9 else LAB["melevel"][code])
        out.append(("Mother's education", code, lab, eqv(c.melevel, code), d_all))
    for code in sorted(c.HH7.unique()):
        m = eqv(c.HH7, code)
        out.append(("State", int(code), LAB["HH7"][code].title().replace("Fct", "FCT"), m, p[m].nunique() - 1))
    return out


COH = {k: df[(df.UF17 == 1) & df.CAGE.between(lo, hi)].reset_index(drop=True) for k, (lo, hi) in
       {"12-23 m": (12, 23), "24-35 m": (24, 35)}.items()}
c = COH["12-23 m"]
e, U = classify(c)
p1, p3, m1 = e["Penta1"], e["Penta3"], e["MCV1"]
IND = {  # name: (y, restriction to denominator, unknown-status vector)
    "Penta1 coverage": (p1, None, U["p1"]),
    "Penta3 coverage": (p3, None, U["p3"]),
    "MCV1 coverage": (m1, None, U["m1"]),
    "Zero-dose prevalence (no Penta1)": (~p1, None, U["p1"]),
    "Penta1-to-Penta3 dropout": (~p3, p1, U["do"]),
}
rows = []
for dim, code, lab, m, dfree in domains(c):
    for ind, (y, restrict, unk) in IND.items():
        d = m & (restrict if restrict is not None else True)
        rows.append({"cohort": "12-23 m", "dimension": dim, "code": code, "domain": lab, "indicator": ind,
                     **estimate(c, y, d, unk, dfree, lab if dim == "State" else None)})
R = pd.DataFrame(rows)

# ---- zero-dose sensitivity (three separate results) ----
sens = []
for dim, code, lab, m, dfree in domains(c):
    if dim == "State":
        continue
    sens.append({"analysis": "1 Primary: no Penta1, unknown counted as not vaccinated (12-23 m)", "dimension": dim, "code": code,
                 "domain": lab, **estimate(c, ~p1, m, U["p1"], dfree)})
    sens.append({"analysis": "2 Sensitivity S1: unknown-status children excluded (12-23 m)", "dimension": dim, "code": code,
                 "domain": lab, **estimate(c, ~p1, m & ~U["p1"], np.zeros(len(c), bool), dfree)})
c24 = COH["24-35 m"]
e24, U24 = classify(c24)
for dim, code, lab, m, dfree in domains(c24):
    if dim == "State":
        continue
    sens.append({"analysis": "3 Sensitivity S2: same definition, children 24-35 m", "dimension": dim, "code": code,
                 "domain": lab, **estimate(c24, ~e24["Penta1"], m, U24["p1"], dfree)})
SENS = pd.DataFrame(sens)

# ---- DTP categories (mutually exclusive; zero-dose takes priority, see issue #50) ----
w = c.chweight.to_numpy(float)
S, P = c.stratum.to_numpy(), c.PSU.to_numpy()
cats = []
for dim, code, lab, m, dfree in domains(c):
    if dim == "State":
        continue
    for cat, y in [("Zero-dose (no Penta1)", ~p1), ("Penta1 received, Penta3 not received", p1 & ~p3),
                   ("Penta1 and Penta3 received", p1 & p3)]:
        rr = estimate(c, y, m, np.zeros(len(c), bool), dfree)
        cats.append({"dimension": dim, "code": code, "domain": lab, "category": cat,
                     **{k: rr[k] for k in ["unweighted_n", "weighted_denominator", "weighted_numerator", "estimate_pct", "se_pp",
                                           "ci95_lower_pct", "ci95_upper_pct", "flags"]}})
CATS = pd.DataFrame(cats)

# ---- dropout formulas (national + non-state domains) ----
dro = []
for dim, code, lab, m, dfree in domains(c):
    if dim == "State":
        continue
    W1 = (w * m * p1).sum()
    W3 = (w * m * p3).sum()
    Wd = (w * m).sum()
    dro.append({"dimension": dim, "code": code, "domain": lab,
                "penta1_coverage_pct": 100 * W1 / Wd, "penta3_coverage_pct": 100 * W3 / Wd,
                "coverage_difference_pp (NOT dropout)": 100 * (W1 - W3) / Wd,
                "dropout_primary_pct = W(P1 & not P3)/W(P1)": 100 * (w * m * p1 * ~p3).sum() / W1,
                "dropout_WHO_coverage_formula_pct = (cov1-cov3)/cov1": 100 * (W1 - W3) / W1,
                "penta3_without_penta1_weighted": (w * m * p3 * ~p1).sum()})
DRO = pd.DataFrame(dro)

# ---- statistical comparisons (non-state dimensions only) ----
d_all = c.PSU.nunique() - c.stratum.nunique()
tq = stats.t.ppf(0.975, d_all)


def joint(y, masks):
    rs, Z = [], []
    for mk in masks:
        r, z = zvec(y.astype(float), w, mk.astype(float))
        rs.append(r)
        Z.append(z)
    return np.array(rs), psu_totals(np.column_stack(Z), S, P)


tests, pairs, gaps = [], [], []
GROUPS = {"Zone": [(lab, m) for dim, code, lab, m, _ in domains(c) if dim == "Zone"],
          "Area": [(lab, m) for dim, code, lab, m, _ in domains(c) if dim == "Area"],
          "Wealth quintile": [(lab, m) for dim, code, lab, m, _ in domains(c) if dim == "Wealth quintile"],
          "Mother's education": [(lab, m) for dim, code, lab, m, _ in domains(c) if dim == "Mother's education" and code != 9]}
for ind, (y, restrict, _) in IND.items():
    rmask = restrict if restrict is not None else np.ones(len(c), bool)
    for dim, grp in GROUPS.items():
        r, V = joint(y, [m & rmask for _, m in grp])
        k = len(r)
        C = np.hstack([np.eye(k - 1), -np.ones((k - 1, 1))])
        diff = C @ r
        Wst = float(diff @ np.linalg.solve(C @ V @ C.T, diff))
        F = Wst * (d_all - k + 2) / (d_all * (k - 1))
        tests.append({"indicator": ind, "dimension": dim, "groups": k, "adjusted_wald_F": F, "df_num": k - 1,
                      "df_den": d_all - k + 2, "p_value": stats.f.sf(F, k - 1, d_all - k + 2)})
        if dim == "Zone":
            rows_p = []
            for i, j in itertools.combinations(range(k), 2):
                sd = np.sqrt(V[i, i] + V[j, j] - 2 * V[i, j])
                rows_p.append({"indicator": ind, "zone_a": grp[i][0], "zone_b": grp[j][0], "a_pct": 100 * r[i], "b_pct": 100 * r[j],
                               "difference_pp": 100 * (r[i] - r[j]), "se_pp": 100 * sd,
                               "ci95_lower_pp": 100 * (r[i] - r[j] - tq * sd), "ci95_upper_pp": 100 * (r[i] - r[j] + tq * sd),
                               "p_value": 2 * stats.t.sf(abs((r[i] - r[j]) / sd), d_all)})
            pr = pd.DataFrame(rows_p)
            order = np.argsort(pr.p_value.to_numpy())
            m_ = len(pr)
            adj = np.empty(m_)
            running = 0.0
            for rank, idx in enumerate(order):
                running = max(running, min(1.0, (m_ - rank) * pr.p_value.iloc[idx]))
                adj[idx] = running
            pr["p_holm"] = adj
            pr["significant_holm_0.05"] = pr.p_holm < 0.05
            pairs.append(pr)
    for name, a, b in [("Wealth: poorest vs richest", eqv(c.windex5, 1), eqv(c.windex5, 5)),
                       ("Mother's education: no education vs higher/tertiary", eqv(c.melevel, 0), eqv(c.melevel, 4)),
                       ("Area: rural vs urban", eqv(c.HH6, 2), eqv(c.HH6, 1))]:
        r, V = joint(y, [a & rmask, b & rmask])
        sd = np.sqrt(V[0, 0] + V[1, 1] - 2 * V[0, 1])
        g = {"indicator": ind, "comparison": name, "group_a_pct": 100 * r[0], "group_b_pct": 100 * r[1],
             "difference_pp": 100 * (r[0] - r[1]), "se_pp": 100 * sd, "ci95_lower_pp": 100 * (r[0] - r[1] - tq * sd),
             "ci95_upper_pp": 100 * (r[0] - r[1] + tq * sd), "p_value": 2 * stats.t.sf(abs((r[0] - r[1]) / sd), d_all)}
        if min(r) > 0:
            sl = np.sqrt(V[0, 0] / r[0] ** 2 + V[1, 1] / r[1] ** 2 - 2 * V[0, 1] / (r[0] * r[1]))
            g.update({"ratio_a_over_b": r[0] / r[1], "ratio_ci95_lower": np.exp(np.log(r[0] / r[1]) - tq * sl),
                      "ratio_ci95_upper": np.exp(np.log(r[0] / r[1]) + tq * sl)})
        gaps.append(g)
TESTS, PAIRS, GAPS = pd.DataFrame(tests), pd.concat(pairs, ignore_index=True), pd.DataFrame(gaps)

# ---- unknown-status detail (national) ----
nh_detail = {
    "Penta1/zero-dose unknown (approved S1 definition)": U["p1"],
    "Penta3 status uncertain (incl. Penta count DK)": U["p3"],
    "MCV1 status uncertain": U["m1"],
    "Penta1 recipients with Penta3 status uncertain (dropout)": U["do"],
}
UNK = pd.DataFrame([{"item": k, "unweighted_n": int(v.sum()), "weighted_pct_of_12_23_cohort": 100 * (w * v).sum() / w.sum(),
                     "classification_under_specification": "counted as not vaccinated (VCQI convention)"} for k, v in nh_detail.items()])

# ======================= QUALITY ASSURANCE =======================
QA = {}
nat = R[R.dimension == "National"].set_index("indicator")
p4 = pd.read_csv(os.path.join(p4dir, "tc11_results.csv"))
p4 = p4[p4.run == "PRIMARY"].set_index("indicator")
QA["national_vs_phase4"] = {ind: {"phase6": nat.loc[f"{ind} coverage", "estimate_pct"], "phase4_either": p4.loc[ind, "either"],
                                  "published": p4.loc[ind, "pub_either"],
                                  "abs_diff_vs_phase4": abs(nat.loc[f"{ind} coverage", "estimate_pct"] - p4.loc[ind, "either"])}
                            for ind in ["Penta1", "Penta3", "MCV1"]}
QA["national_denominator"] = {"unweighted_n": int(nat.loc["Penta1 coverage", "unweighted_n"]),
                              "weighted_denominator": nat.loc["Penta1 coverage", "weighted_denominator"],
                              "published_weighted_N_TC1.1": 5652}
cons = []
for ind in IND:
    natv = nat.loc[ind]
    for dim in ["Zone", "Area", "Wealth quintile", "Mother's education", "State"]:
        x = R[(R.dimension == dim) & (R.indicator == ind)]
        num = (x.weighted_denominator * x.estimate_pct.fillna(0) / 100).sum()
        # suppressed cells have NaN estimates; recompute their numerators from the masks for the identity check
        if x.estimate_pct.isna().any():
            for _, rr in x[x.estimate_pct.isna()].iterrows():
                mk = [mm for dd, cc, ll, mm, _ in domains(c) if dd == dim and cc == rr.code][0]
                yv, rs, _ = IND[ind]
                dd_ = mk & (rs if rs is not None else True)
                num += (w * dd_ * yv).sum()
        cons.append({"indicator": ind, "dimension": dim, "unweighted_n_sum": int(x.unweighted_n.sum()),
                     "unweighted_n_national": int(natv.unweighted_n),
                     "weighted_denominator_sum": x.weighted_denominator.sum(), "weighted_denominator_national": natv.weighted_denominator,
                     "weighted_average_of_subgroups_pct": 100 * num / x.weighted_denominator.sum(),
                     "national_pct": natv.estimate_pct})
CONS = pd.DataFrame(cons)
CONS["n_ok"] = CONS.unweighted_n_sum == CONS.unweighted_n_national
CONS["wden_ok"] = (CONS.weighted_denominator_sum - CONS.weighted_denominator_national).abs() < 1e-6
CONS["average_ok"] = (CONS.weighted_average_of_subgroups_pct - CONS.national_pct).abs() < 1e-9
QA["subgroup_consistency_all_ok"] = bool(CONS[["n_ok", "wden_ok", "average_ok"]].all().all())
sev = pd.read_csv(os.path.join(p5dir, "se_validation.csv"))
sev = sev[sev.indicator == "TC.3"].reset_index(drop=True)
mine = R[R.indicator == "Penta3 coverage"]
mine = pd.concat([mine[mine.dimension == d] for d in ["National", "Area", "Zone", "State"]])
QA["penta3_se_vs_phase5_validated"] = {"domains": len(sev),
                                       "max_abs_diff_proportion": float((mine.se_pp.to_numpy() / 100 - sev.se.to_numpy().astype(float)).__abs__().max()),
                                       "unweighted_n_all_match_published": bool((mine.unweighted_n.to_numpy() == sev.pub_unw_n.to_numpy()).all()),
                                       "se_matches_published_3dp": int(((mine.se_pp.to_numpy() / 100).round(3) - sev.pub_se.to_numpy() <= 0.0011).sum())}
ok = R.dropna(subset=["estimate_pct"])
QA["ci_checks"] = {"estimates_with_ci": int(ok.ci95_lower_pct.notna().sum()), "estimates": len(ok),
                   "lower<=est<=upper": bool(((ok.ci95_lower_pct <= ok.estimate_pct) & (ok.estimate_pct <= ok.ci95_upper_pct)).all()),
                   "within_0_100": bool(((ok.ci95_lower_pct >= 0) & (ok.ci95_upper_pct <= 100)).all()),
                   "report_style_ci_below_0_count": int((ok.ci_report_style_lower_pct < 0).sum()),
                   "se_positive": bool((ok.se_pp > 0).all()),
                   "deff_range": [float(ok.deff.min()), float(ok.deff.max())]}
QA["zero_dose_equals_100_minus_penta1"] = bool(np.allclose(R[R.indicator.str.startswith("Zero")].estimate_pct.fillna(-1).to_numpy(),
                                                           (100 - R[R.indicator == "Penta1 coverage"].estimate_pct).fillna(-1).to_numpy()))
cv = CATS.dropna(subset=["estimate_pct"])
QA["categories_sum_to_100_max_err_unsuppressed"] = float((cv.groupby(["dimension", "code"]).estimate_pct.sum() - 100).abs().max())
QA["categories_suppressed_domains"] = sorted(set(CATS[CATS.estimate_pct.isna()].domain))
gapf = DRO.iloc[:, 7] - DRO.iloc[:, 6]
W1s = DRO.penta1_coverage_pct  # explained gap = 100 * W(P3 & not P1) / W(P1)
expl = 100 * DRO.penta3_without_penta1_weighted / (DRO.penta1_coverage_pct / 100 * pd.Series([(w * mm).sum() for dd, cc, ll, mm, _ in domains(c) if dd != "State"]))
QA["dropout_formula_gap"] = {"max_abs_diff_pp": float(gapf.abs().max()),
                             "domain_of_max": DRO.domain.iloc[int(gapf.abs().idxmax())],
                             "gap_fully_explained_by_issue50_child": bool(np.allclose(-gapf.to_numpy(), expl.to_numpy(), atol=1e-9)),
                             "domains_with_nonzero_gap": DRO.domain[gapf.abs() > 1e-9].tolist()}
QA["penta3_without_penta1"] = {"unweighted_n": int((p3 & ~p1).sum()), "weighted_pct": 100 * (w * (p3 & ~p1)).sum() / w.sum()}
s1 = SENS[SENS.analysis.str.startswith("2")].set_index(["dimension", "code"]).estimate_pct
pr_ = SENS[SENS.analysis.str.startswith("1")].set_index(["dimension", "code"]).estimate_pct
QA["S1_le_primary_all_domains"] = bool(((s1 - pr_).dropna() <= 1e-12).all())
QA["S1_unknown_excluded_n"] = int(U["p1"].sum())
QA["suppressed_cells"] = R[R["flags"].str.contains("SUPPRESSED")][["dimension", "domain", "indicator", "unweighted_n"]].to_dict("records")
QA["flag_counts_states"] = R[R.dimension == "State"]["flags"].replace("", "none").value_counts().to_dict()
QA["special_warning_states"] = sorted(R[R.special_warning != ""].domain.unique().tolist())
QA["state_rows_in_code_order"] = bool((R[R.dimension == "State"].groupby("indicator").code.apply(lambda s: s.is_monotonic_increasing)).all())

os.makedirs(outdir, exist_ok=True)
for name, t in [("estimates", R), ("zero_dose_sensitivity", SENS), ("dtp_categories", CATS), ("dropout_formulas", DRO),
                ("tests_heterogeneity", TESTS), ("zone_pairwise", PAIRS), ("equity_gaps", GAPS), ("unknown_status", UNK),
                ("qa_subgroup_consistency", CONS)]:
    t.to_csv(os.path.join(outdir, f"p6_{name}.csv"), index=False)
json.dump(QA, open(os.path.join(outdir, "p6_qa.json"), "w"), indent=2, default=float)
print(json.dumps({k: v for k, v in QA.items() if k != "suppressed_cells"}, indent=1, default=float))
print("suppressed:", QA["suppressed_cells"])
