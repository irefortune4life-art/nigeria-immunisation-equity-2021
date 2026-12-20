"""Phase 6 diagnostic: children with Penta3 evidence but no Penta1 evidence under the original specification.
Aggregate counts only. Usage: python -I 19a_phase6_penta3_without_penta1.py <scripts_dir> <ch.sav> <out_dir>"""
import os
import sys

import pandas as pd

scripts_dir, sav, outdir = sys.argv[1:4]
src = open(os.path.join(scripts_dir, "13_tc11_benchmark.py"), encoding="utf-8").read()
ns = {"__name__": "p6a"}
sys.argv = ["13", sav, outdir]
exec(compile(src[:src.index("BASE = dict(")], "13[defs]", "exec"), ns)
df, evidence = ns["df"], ns["evidence"]
BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)
for lo, hi in [(12, 23), (24, 35)]:
    c = df[(df.UF17 == 1) & df.CAGE.between(lo, hi)].reset_index(drop=True)
    card, rec, holder = evidence(c, BASE)
    p1 = card["Penta1"] | rec["Penta1"]
    p3 = card["Penta3"] | rec["Penta3"]
    x = c[p3 & ~p1]
    print(f"{lo}-{hi}: n={len(x)} weighted={x.chweight.sum():.2f} holders={int(holder[p3 & ~p1].sum())}")
    print(" card P3:", int(card["Penta3"][p3 & ~p1].sum()), "rec P3:", int(rec["Penta3"][p3 & ~p1].sum()))
    for v in ["IM6PENTA1D", "IM6PENTA2D", "IM6PENTA3D", "IM20", "IM21", "IM11"]:
        print("  ", v, x[v].value_counts(dropna=False).sort_index().to_dict())
