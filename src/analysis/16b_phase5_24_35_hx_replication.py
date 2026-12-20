"""Phase 5 Part B, SEPARATE replication sensitivity (Option A): 24-35 m cohort under the exact historical
mics2vcqi rules HX1+HX2 (patched evidence() from script 15). Not the analytic standard. Aggregates only.

Usage: python -I 16b_phase5_24_35_hx_replication.py <scripts_dir> <ch.sav> <out_dir>
"""
import os
import sys

import pandas as pd

scripts_dir, sav, outdir = sys.argv[1:4]
s15 = open(os.path.join(scripts_dir, "15_dx_historical_code_check.py"), encoding="utf-8").read()
g = {"__name__": "s15_patch"}
exec(compile(s15[:s15.index('ns = {"__name__"')], "15[patch]", "exec"), g)   # builds patched `defs`
s16 = open(os.path.join(scripts_dir, "16_phase5_cohort_24_35.py"), encoding="utf-8").read()
ns = {"__name__": "hx"}
sys.argv = ["13", sav, outdir]
body = s16[s16.index("PUB = {"):s16.index("done = df.UF17 == 1")]
exec(compile(g["defs"], "13[patched defs]", "exec"), ns)
ns["BASE"] = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False,
                  HX1=True, HX2=True)
import numpy as np  # noqa: E402
ns["np"] = np
exec(compile(body, "16[compute]", "exec"), ns)
df = ns["df"]
coh = df[(df.UF17 == 1) & df.CAGE.between(24, 35)].reset_index(drop=True)
res, info = ns["compute"](coh, coh.chweight.to_numpy(dtype=float))
rows = [{"run": "HX1+HX2_24_35 (replication only)", "indicator": k, "records": v[0], "mothers_report": v[1], "either": v[2],
         "pub_records": ns["PUB"][k][0], "pub_mothers_report": ns["PUB"][k][1], "pub_either": ns["PUB"][k][2]} for k, v in res.items()]
R = pd.DataFrame(rows)
for col in ["records", "mothers_report", "either"]:
    R[f"diff_{col}"] = R[col] - R[f"pub_{col}"]
    R[f"within01_{col}"] = (R[col].round(1) - R[f"pub_{col}"]).abs() <= 0.1 + 1e-9
os.makedirs(outdir, exist_ok=True)
R.to_csv(os.path.join(outdir, "tc11_24_35_hx_replication.csv"), index=False)
print("cells within 0.1:", int(R[[c for c in R.columns if c.startswith("within01")]].to_numpy().sum()), "/", 3 * len(R))
print(R[~(R.within01_records & R.within01_mothers_report & R.within01_either)][["indicator", "records", "mothers_report", "either", "pub_records", "pub_mothers_report", "pub_either"]].round(2).to_string(index=False))
