"""Phase 6 clarification: multiple-comparison audit of the Phase 6 design-based tests.

Reads the STORED test statistics written by 20_phase6_formal_estimates.py (no microdata, no re-estimation):
- p6_tests_heterogeneity.csv  (design-adjusted Wald F, 5 indicators x 4 dimensions = 20 tests)
- p6_equity_gaps.csv          (design-based t tests of two-group differences, 15 tests)
- p6_zone_pairwise.csv        (design-based t tests of zone pairs, 75 tests; Holm applied within indicator)
Recomputes p-values on the log scale (stored p-values underflow to 0) and applies Holm adjustment over wider
families. Because zero-dose = 100 - Penta1, the Penta1 and zero-dose tests are identical; families are given
both with all tests and with the duplicates removed.

Usage: python -I 21_phase6_multiplicity_check.py <formal_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

d = sys.argv[1]
H = pd.read_csv(os.path.join(d, "p6_tests_heterogeneity.csv"))
G = pd.read_csv(os.path.join(d, "p6_equity_gaps.csv"))
P = pd.read_csv(os.path.join(d, "p6_zone_pairwise.csv"))
DF = 1742  # design df used for every t test (#PSU - #strata)


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (m - rank) * p[i]))
        adj[i] = run
    return adj


H["log10_p"] = stats.f.logsf(H.adjusted_wald_F, H.df_num, H.df_den) / np.log(10)
for t in (G, P):
    t["t_stat"] = t.difference_pp / t.se_pp
    t["log10_p"] = (np.log(2) + stats.t.logsf(t.t_stat.abs(), DF)) / np.log(10)
    t["p_recomputed"] = 10 ** t.log10_p
P["p_stored_vs_recomputed_maxdiff"] = (P.p_value - P.p_recomputed).abs()

dup = "Zero-dose prevalence (no Penta1)"
out = {}
H["p"] = 10 ** H.log10_p
H["p_holm_all20"] = holm(H.p)
out["heterogeneity"] = {"tests": len(H), "max_log10_p": float(H.log10_p.max()), "max_p_holm_all20": float(H.p_holm_all20.max()),
                        "all_significant_after_holm": bool((H.p_holm_all20 < 0.05).all())}
G["p_holm_all15"] = holm(G.p_recomputed)
out["two_group_gaps"] = {"tests": len(G), "max_unadjusted_p": float(G.p_recomputed.max()),
                         "max_p_holm_all15": float(G.p_holm_all15.max()),
                         "all_significant_after_holm": bool((G.p_holm_all15 < 0.05).all())}
P["p_holm_all75"] = holm(P.p_recomputed)
uniq = P.indicator != dup
P.loc[uniq, "p_holm_unique60"] = holm(P.loc[uniq, "p_recomputed"])
mirror = P[P.indicator == "Penta1 coverage"].set_index(["zone_a", "zone_b"]).p_holm_unique60
zd = P.indicator == dup
P.loc[zd, "p_holm_unique60"] = [mirror[(a, b)] for a, b in zip(P.loc[zd, "zone_a"], P.loc[zd, "zone_b"])]
for col in ["p_holm", "p_holm_all75", "p_holm_unique60"]:
    P[f"sig_{col}"] = P[col] < 0.05
changed = P[(P.sig_p_holm != P.sig_p_holm_all75) | (P.sig_p_holm != P.sig_p_holm_unique60)]
out["zone_pairwise"] = {"tests": len(P), "max_abs_stored_vs_recomputed_p": float(P.p_stored_vs_recomputed_maxdiff.max()),
                        "significant_within_indicator_holm": int(P.sig_p_holm.sum()),
                        "significant_family_holm_all75": int(P.sig_p_holm_all75.sum()),
                        "significant_family_holm_unique60_dupes_mirrored": int(P.sig_p_holm_unique60.sum()),
                        "pairs_whose_conclusion_changes": changed[["indicator", "zone_a", "zone_b", "difference_pp", "p_recomputed",
                                                                   "p_holm", "p_holm_all75", "p_holm_unique60"]].to_dict("records")}
north = {"North East", "North West"}
others = {"North Central", "South East", "South South", "South West"}
nn = P[(P.zone_a.isin(north) & P.zone_b.isin(others)) | (P.zone_b.isin(north) & P.zone_a.isin(others))]
out["claim_north_vs_other_zones"] = {ind: {"pairs": int(len(g)), "all_sig_within": bool(g.sig_p_holm.all()),
                                           "all_sig_family75": bool(g.sig_p_holm_all75.all())}
                                     for ind, g in nn.groupby("indicator")}
ne = P[(P.indicator == "Penta1-to-Penta3 dropout") & ((P.zone_a == "North East") | (P.zone_b == "North East"))
       & (P.zone_a.isin({"South East", "South South", "South West"}) | P.zone_b.isin({"South East", "South South", "South West"}))]
out["claim_NE_dropout_vs_southern"] = ne[["zone_a", "zone_b", "difference_pp", "p_holm", "p_holm_all75"]].to_dict("records")

H.to_csv(os.path.join(d, "p6_multiplicity_heterogeneity.csv"), index=False)
G.to_csv(os.path.join(d, "p6_multiplicity_gaps.csv"), index=False)
P.to_csv(os.path.join(d, "p6_multiplicity_zone_pairwise.csv"), index=False)
json.dump(out, open(os.path.join(d, "p6_multiplicity_summary.json"), "w"), indent=2, default=float)
print(json.dumps(out, indent=1, default=float))
print(H[["indicator", "dimension", "adjusted_wald_F", "log10_p"]].round(1).to_string())
print(G[["indicator", "comparison", "t_stat", "log10_p"]].round(1).to_string())
