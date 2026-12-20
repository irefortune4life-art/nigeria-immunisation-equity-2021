"""Phase 5 Part E: validate the design-based variance method against the report's sampling-error tables
(SE.1-SE.46) for TC.3 (DTP3, 12-23 m), TC.6 (PCV3, 12-23 m) and TC.10 (MCV2, 24-35 m).

Method: Taylor linearisation for a weighted ratio (proportion), stratified single-stage cluster design treated
as with-replacement PSUs (strata = `stratum`, PSU = `PSU`, weight = `chweight`); domain (subpopulation) estimation
keeps all PSUs with zero contributions outside the domain. Same as SPSS Complex Samples (WR) / Stata svy / R survey.
Indicator classification uses evidence() from 13_tc11_benchmark.py UNCHANGED.
Only published values and agreement statistics are written; no new domain estimates are reported.

Usage: python -I 18_phase5_variance_validation.py <scripts_dir> <ch.sav> <report_text.txt> <out_dir>
"""
import os
import re
import sys

import numpy as np
import pandas as pd

scripts_dir, sav, report_txt, outdir = sys.argv[1:5]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
ns = {"__name__": "p5e"}
sys.argv = ["13", sav, outdir]
exec(compile(src[:src.index("BASE = dict(")], "13[defs]", "exec"), ns)
df, evidence = ns["df"], ns["evidence"]
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)

# ---- parse published SE tables ----
txt = open(report_txt, encoding="utf-8").read().splitlines()
pub, dom = [], None
hdr = re.compile(r"^Table SE\.(\d+): Sampling errors: (.+?)\s*$")
row = re.compile(r"TC\.(3|6|10)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d,]+)\s+([\d,]+)\s+([\d.]+)\s+([\d.]+)")
for i, l in enumerate(txt):
    if i < 41800:
        continue
    m = hdr.match(l.strip())
    if m:
        dom = (int(m.group(1)), m.group(2).strip())
        continue
    m = row.search(l)
    if m and dom:
        g = m.groups()
        pub.append({"se_table": dom[0], "domain": dom[1], "indicator": "TC." + g[0], "pub_r": float(g[1]), "pub_se": float(g[2]),
                    "pub_deff": float(g[4]), "pub_w_n": int(g[6].replace(",", "")), "pub_unw_n": int(g[7].replace(",", ""))})
P = pd.DataFrame(pub).drop_duplicates(["se_table", "indicator"])

# ---- domains ----
ZONES = {4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6}           # SE.4..SE.9 -> zone codes
STATE_ORDER = list(range(1, 38))                         # SE.10..SE.46 -> HH7 1..37 (alphabetical, FCT last)


def domain_mask(c, t):
    if t == 1:
        return np.ones(len(c), bool)
    if t == 2:
        return (c.HH6 == 1).to_numpy()
    if t == 3:
        return (c.HH6 == 2).to_numpy()
    if t in ZONES:
        return (c.zone == ZONES[t]).to_numpy()
    return (c.HH7 == STATE_ORDER[t - 10]).to_numpy()


def taylor(y, w, d, strata, psu):
    """Ratio estimate of mean(y) in domain d, linearised variance (WR, stratified clusters)."""
    wd = w * d
    r = (wd * y).sum() / wd.sum()
    z = wd * (y - r) / wd.sum()
    t = pd.DataFrame({"h": strata, "psu": psu, "z": z}).groupby(["h", "psu"]).z.sum().reset_index()
    v = 0.0
    for _, g in t.groupby("h"):
        n_h = len(g)
        if n_h > 1:
            v += n_h / (n_h - 1) * ((g.z - g.z.mean()) ** 2).sum()
    n = int(d.sum())
    deff = v / (r * (1 - r) / (n - 1)) if 0 < r < 1 and n > 1 else np.nan
    return r, np.sqrt(v), deff, n, float(wd.sum())


done = df.UF17 == 1
res = []
for ind, lo, hi, dose in [("TC.3", 12, 23, "Penta3"), ("TC.6", 12, 23, "PCV3"), ("TC.10", 24, 35, "MCV2")]:
    c = df[done & df.CAGE.between(lo, hi)].reset_index(drop=True)
    card, rec, _ = evidence(c, BASE)
    y = (card[dose] | rec[dose]).astype(float)
    w = c.chweight.to_numpy(dtype=float)
    for t in sorted(P[P.indicator == ind].se_table.unique()):
        d = domain_mask(c, t).astype(float)
        r, se, deff, n, wn = taylor(y, w, d, c.stratum.to_numpy(), c.PSU.to_numpy())
        p = P[(P.indicator == ind) & (P.se_table == t)].iloc[0]
        res.append({"se_table": t, "domain": p.domain, "indicator": ind, "unw_n": n, "pub_unw_n": p.pub_unw_n,
                    "w_n": round(wn), "pub_w_n": p.pub_w_n, "r_diff": round(r - p.pub_r, 4),
                    "se": round(se, 4), "pub_se": p.pub_se, "se_diff": round(se - p.pub_se, 4),
                    "deff": round(deff, 3), "pub_deff": p.pub_deff})
R = pd.DataFrame(res)
os.makedirs(outdir, exist_ok=True)
R.to_csv(os.path.join(outdir, "se_validation.csv"), index=False)
R["kind"] = np.select([R.se_table == 1, R.se_table.isin([2, 3]), R.se_table.between(4, 9)], ["national", "area", "zone"], "state")
R["se_rel_diff"] = (R.se - R.pub_se) / R.pub_se
R["se_match_rounded"] = (R.se.round(3) - R.pub_se).abs() <= 0.0011
R["unw_n_match"] = R.unw_n == R.pub_unw_n
R["r_match"] = R.r_diff.abs() <= 0.0006
summ = R.groupby(["kind", "indicator"]).agg(domains=("se", "size"), unw_n_match=("unw_n_match", "sum"), r_match=("r_match", "sum"),
                                              se_match_rounded=("se_match_rounded", "sum"),
                                              median_abs_rel_se_diff=("se_rel_diff", lambda s: round(s.abs().median(), 3)),
                                              max_abs_rel_se_diff=("se_rel_diff", lambda s: round(s.abs().max(), 3)))
summ.to_csv(os.path.join(outdir, "se_validation_summary.csv"))
print("parsed published rows:", len(P), "| tables:", P.se_table.nunique())
print(summ.to_string())
print(R[R.kind != "state"][["domain", "indicator", "unw_n", "pub_unw_n", "r_diff", "se", "pub_se", "deff", "pub_deff"]].to_string(index=False))
worst = R.assign(a=R.se_rel_diff.abs()).sort_values("a", ascending=False).head(8)
print(worst[["domain", "indicator", "unw_n", "pub_unw_n", "se", "pub_se", "deff", "pub_deff"]].to_string(index=False))
