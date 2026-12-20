"""Phase 6: render markdown tables from the Phase 6 aggregate CSVs (no hand-typed figures).
Usage: python -I 19b_phase6_tables.py <phase6_dir>  -> writes <phase6_dir>/phase6_tables.md"""
import os
import sys

import pandas as pd

d = sys.argv[1]
R = pd.read_csv(os.path.join(d, "equity_estimates.csv"), keep_default_na=False, na_values=[""])
C = pd.read_csv(os.path.join(d, "dtp_categories.csv"), keep_default_na=False, na_values=[""])
G = pd.read_csv(os.path.join(d, "equity_gaps.csv"))
R["flags"] = R["flags"].fillna("")
IND = ["Penta1", "Penta3", "MCV1", "Zero-dose (no Penta1)", "Penta1-Penta3 dropout (among Penta1 recipients)"]
SHORT = {"Penta1": "Penta1", "Penta3": "Penta3", "MCV1": "MCV1", "Zero-dose (no Penta1)": "Zero-dose",
         "Penta1-Penta3 dropout (among Penta1 recipients)": "Dropout P1→P3"}


def cell(r):
    s = f"{r.pct:.1f} ({r.ci95_lo_logit:.1f}–{r.ci95_hi_logit:.1f})"
    if "n 25-49" in r["flags"]:
        s = f"({s})"
    marks = ("†" if "RSE" in r["flags"] else "") + ("‡" if "n_eff" in r["flags"] else "")
    return s + marks


out = []
for dim in ["National", "Zone", "Area", "Wealth quintile", "Mother's education", "State"]:
    x = R[(R.cohort == "12-23 m") & (R.dimension == dim)]
    out.append(f"\n#### {dim} (12–23 months): % (95% CI)\n")
    out.append("| " + " | ".join(["Domain", "n"] + [SHORT[i] for i in IND]) + " |")
    out.append("|" + "---|" * (2 + len(IND)))
    for code, g in x.groupby("code", sort=True):
        g = g.set_index("indicator")
        out.append("| " + " | ".join([g.domain.iloc[0], f"{int(g.loc['Penta1'].unweighted_n):,}"] + [cell(g.loc[i]) for i in IND]) + " |")
out.append("\n#### Zero-dose sensitivity analyses: % (95% CI)\n")
out.append("| Dimension | Domain | Primary 12–23 m | S1: unknowns excluded | S2: 24–35 m |")
out.append("|---|---|---|---|---|")
for dim in ["National", "Zone", "Area", "Wealth quintile", "Mother's education"]:
    for code in sorted(R[R.dimension == dim].code.unique()):
        def g(coh, ind):
            return R[(R.cohort == coh) & (R.dimension == dim) & (R.code == code) & (R.indicator == ind)].iloc[0]
        p = g("12-23 m", "Zero-dose (no Penta1)")
        out.append(f"| {dim} | {p.domain} | {cell(p)} | {cell(g('12-23 m', 'S1 zero-dose, unknown status excluded'))} | {cell(g('24-35 m', 'S2 zero-dose (no Penta1)'))} |")
out.append("\n#### Mutually exclusive DTP categories, national (12–23 months)\n")
out.append("| Category | % (95% CI) |")
out.append("|---|---|")
for _, r in C[C.dimension == "National"].iterrows():
    out.append(f"| {r.category} | {r.pct:.1f} ({r.ci95_lo_logit:.1f}–{r.ci95_hi_logit:.1f}) |")
out.append("\n#### Equity gaps (12–23 months): group A vs group B\n")
out.append("| Indicator | Comparison | A % | B % | Difference A−B, pp (95% CI) | Ratio A/B (95% CI) |")
out.append("|---|---|---|---|---|---|")
for _, r in G.iterrows():
    out.append(f"| {SHORT.get(r.indicator, r.indicator)} | {r.comparison} | {r.group_a_pct:.1f} | {r.group_b_pct:.1f} | "
               f"{r.difference_pp_a_minus_b:.1f} ({r.diff_ci95_lo:.1f} to {r.diff_ci95_hi:.1f}) | "
               f"{r.ratio_a_over_b:.2f} ({r.ratio_ci95_lo:.2f}–{r.ratio_ci95_hi:.2f}) |")
open(os.path.join(d, "phase6_tables.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("ok", len(out))
