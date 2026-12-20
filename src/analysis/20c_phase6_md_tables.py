"""Phase 6: render markdown tables for the Phase 6 reports from the formal aggregate CSVs (no hand-typed figures).
Usage: python -I 20c_phase6_md_tables.py <formal_dir>  -> <formal_dir>/p6_tables_*.md"""
import os
import sys

import pandas as pd

d = sys.argv[1]
R = pd.read_csv(os.path.join(d, "p6_estimates.csv"), keep_default_na=False, na_values=[""])
S = pd.read_csv(os.path.join(d, "p6_zero_dose_sensitivity.csv"), keep_default_na=False, na_values=[""])
G = pd.read_csv(os.path.join(d, "p6_equity_gaps.csv"))
T = pd.read_csv(os.path.join(d, "p6_tests_heterogeneity.csv"))
P = pd.read_csv(os.path.join(d, "p6_zone_pairwise.csv"))
for t in (R, S):
    t["flags"] = t["flags"].fillna("")
IND = ["Penta1 coverage", "Penta3 coverage", "MCV1 coverage", "Zero-dose prevalence (no Penta1)", "Penta1-to-Penta3 dropout"]
SH = dict(zip(IND, ["Penta1", "Penta3", "MCV1", "Zero-dose", "Dropout P1→P3"]))


def cell(r):
    if pd.isna(r.estimate_pct):
        return "suppressed"
    s = f"{r.estimate_pct:.1f} ({r.ci95_lower_pct:.1f}–{r.ci95_upper_pct:.1f})"
    if "n 25-49" in r["flags"]:
        s = f"({s})"
    return s + ("†" if "RSE" in r["flags"] else "") + ("‡" if "n_eff" in r["flags"] else "")


def wide(dim):
    x = R[R.dimension == dim]
    out = ["| Domain | n | " + " | ".join(SH[i] for i in IND) + " |", "|---|---|" + "---|" * len(IND)]
    for code, g in x.groupby("code", sort=True):
        g = g.set_index("indicator")
        out.append(f"| {g.domain.iloc[0]}{' §' if g.special_warning.fillna('').iloc[0] else ''} | {int(g.loc[IND[0]].unweighted_n):,} | "
                   + " | ".join(cell(g.loc[i]) for i in IND) + " |")
    return "\n".join(out)


nat = R[R.dimension == "National"].set_index("indicator").loc[IND]
n_out = ["| Indicator | Unweighted n | Weighted denominator | Weighted numerator | Estimate % | SE (pp) | 95% CI | Unknown status n (% of denominator) |",
         "|---|---|---|---|---|---|---|---|"]
for ind, r in nat.iterrows():
    n_out.append(f"| {ind} | {int(r.unweighted_n):,} | {r.weighted_denominator:,.1f} | {r.weighted_numerator:,.1f} | {r.estimate_pct:.1f} | "
                 f"{r.se_pp:.2f} | {r.ci95_lower_pct:.1f}–{r.ci95_upper_pct:.1f} | {int(r.unknown_status_n)} ({r.unknown_status_weighted_pct_of_denominator:.2f}%) |")
sens = ["| Dimension | Domain | 1 Primary 12–23 m | 2 S1 unknown excluded | 3 S2 24–35 m |", "|---|---|---|---|---|"]
for (dim, code), g in S.groupby(["dimension", "code"], sort=False):
    g = g.set_index(g.analysis.str[0])
    sens.append(f"| {dim} | {g.domain.iloc[0]} | " + " | ".join(cell(g.loc[k]) if k in g.index else "—" for k in "123") + " |")
gaps = ["| Indicator | Comparison | A % | B % | Difference A−B pp (95% CI) | Ratio A/B (95% CI) | p |", "|---|---|---|---|---|---|---|"]
for _, r in G.iterrows():
    p = "<0.001" if r.p_value < 0.001 else f"{r.p_value:.3f}"
    gaps.append(f"| {SH[r.indicator]} | {r.comparison} | {r.group_a_pct:.1f} | {r.group_b_pct:.1f} | {r.difference_pp:.1f} "
                f"({r.ci95_lower_pp:.1f} to {r.ci95_upper_pp:.1f}) | {r.ratio_a_over_b:.2f} ({r.ratio_ci95_lower:.2f}–{r.ratio_ci95_upper:.2f}) | {p} |")
tests = ["| Indicator | Dimension | Adjusted Wald F (df) | p |", "|---|---|---|---|"]
for _, r in T.iterrows():
    tests.append(f"| {SH[r.indicator]} | {r.dimension} | {r.adjusted_wald_F:.1f} ({r.df_num}, {r.df_den}) | {'<0.001' if r.p_value < 0.001 else round(r.p_value, 3)} |")
ns_ = P[~P["significant_holm_0.05"]]
pairs = ["| Indicator | Zone pair | Difference pp (95% CI) | Holm p |", "|---|---|---|---|"]
for _, r in ns_.iterrows():
    pairs.append(f"| {SH[r.indicator]} | {r.zone_a} vs {r.zone_b} | {r.difference_pp:.1f} ({r.ci95_lower_pp:.1f} to {r.ci95_upper_pp:.1f}) | {r.p_holm:.3f} |")
for name, body in [("national", "\n".join(n_out)), ("zone", wide("Zone")), ("area", wide("Area")), ("wealth", wide("Wealth quintile")),
                   ("education", wide("Mother's education")), ("state", wide("State")), ("sensitivity", "\n".join(sens)),
                   ("gaps", "\n".join(gaps)), ("tests", "\n".join(tests)), ("zone_pairs_not_significant", "\n".join(pairs))]:
    open(os.path.join(d, f"p6_tables_{name}.md"), "w", encoding="utf-8").write(body + "\n")
print("ok", len(P), "pairs;", len(ns_), "not significant after Holm")
