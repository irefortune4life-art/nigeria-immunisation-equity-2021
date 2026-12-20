"""Phase 5 Part C diagnostic: within-state weight concentration (aggregates only).
Usage: python -I 17b_phase5_weight_concentration.py <ch.sav> <out_dir>"""
import os
import sys

import pandas as pd
import pyreadstat

sav, outdir = sys.argv[1:3]
d, m = pyreadstat.read_sav(sav, usecols=["UF17", "CAGE", "HH7", "PSU", "chweight", "survey", "HH6"])
labs = m.variable_value_labels["HH7"]
rows = []
for k, lo, hi in [("12_23", 12, 23), ("24_35", 24, 35)]:
    c = d[(d.UF17 == 1) & d.CAGE.between(lo, hi)]
    for st, g in c.groupby("HH7"):
        w = g.chweight
        pw = g.groupby("PSU").chweight.agg(["first", "size"])
        top = pw.assign(tw=pw["first"] * pw["size"]).sort_values("tw", ascending=False)
        rows.append({"cohort": k, "state": labs.get(st, st), "n": len(g), "PSUs": g.PSU.nunique(),
                     "kish_neff": round(w.sum() ** 2 / (w ** 2).sum(), 1),
                     "max_over_median_weight": round(w.max() / w.median(), 1),
                     "cv_weight": round(w.std() / w.mean(), 2),
                     "top_PSU_share_of_state_weight_pct": round(100 * top.tw.iloc[0] / w.sum(), 1),
                     "top3_PSU_share_pct": round(100 * top.tw.iloc[:3].sum() / w.sum(), 1),
                     "n_in_top_PSU": int(top["size"].iloc[0])})
R = pd.DataFrame(rows)
os.makedirs(outdir, exist_ok=True)
R.to_csv(os.path.join(outdir, "geo_state_weight_concentration.csv"), index=False)
print(R[R.cohort == "12_23"].sort_values("kish_neff").head(12).to_string(index=False))
print(R[R.cohort == "24_35"].sort_values("kish_neff").head(6).to_string(index=False))
print("states with neff<50:", {k: int((g.kish_neff < 50).sum()) for k, g in R.groupby("cohort")})
