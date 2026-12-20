"""Phase 4: reproduce Table TC.1.1 (children 12-23 months, crude columns) from ch.sav.

Implements MICS_TC11_CODING_SPECIFICATION.md exactly: the primary specification and the
pre-declared sensitivity variants (K1b, K2b, O1b, L1b, C1b, H1b, F1b, W1b, W1c).
Reads ch.sav only. Writes aggregate results only (no record-level data).

Usage: python -I 13_tc11_benchmark.py <ch.sav> <out_dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyreadstat

sav, outdir = sys.argv[1:3]
os.makedirs(outdir, exist_ok=True)
df, _ = pyreadstat.read_sav(sav, apply_value_formats=False)

# Published TC.1.1, children 12-23 months (REP PDF p.187): records, mother's report, either
PUB = {"BCG": (55.1, 18.9, 74.1), "OPV0": (52.3, 17.9, 70.2), "OPV1": (53.6, 24.4, 78.0),
       "OPV2": (50.7, 17.7, 68.4), "OPV3": (47.7, 8.5, 56.2), "IPV": (44.7, 17.5, 62.2),
       "OPV3+IPV": (44.5, 4.3, 48.8), "HepB0": (49.9, 17.3, 67.2), "Penta1": (53.4, 16.9, 70.3),
       "Penta2": (50.6, 14.0, 64.6), "Penta3": (47.4, 9.2, 56.6), "PCV1": (53.5, 15.6, 69.1),
       "PCV2": (50.6, 12.0, 62.6), "PCV3": (47.4, 7.3, 54.7), "MCV1": (41.6, 18.8, 60.3),
       "YF": (40.8, 18.1, 58.9), "MenA": (37.5, 17.4, 54.9), "Basic": (40.5, 2.6, 44.2),
       "All1YL": (32.6, 1.3, 35.6), "NoVacc": (0.3, 17.7, 17.8)}
PUB_N = (3163, 2489, 5652)
CARDVAR = {"BCG": "B", "OPV0": "P0", "OPV1": "P1", "OPV2": "P2", "OPV3": "P3", "IPV": "I", "HepB0": "H0",
           "Penta1": "PENTA1", "Penta2": "PENTA2", "Penta3": "PENTA3", "PCV1": "PCV1", "PCV2": "PCV2",
           "PCV3": "PCV3", "MCV1": "N1", "MCV2": "N2", "YF": "Y", "MenA": "MV"}


def eq(s, v):
    return (s == v).fillna(False).to_numpy()


def evidence(c, o):
    """Return dict dose -> (card, recall) boolean arrays for cohort frame c under options o."""
    holder = c["IM6BD"].notna().to_numpy()
    card, rec = {}, {}
    for dose, code in CARDVAR.items():
        d = c[f"IM6{code}D"]
        cd = d.notna() & ~d.isin([0, 66])
        if o["K1b"]:
            cd &= d != 99
        card[dose] = cd.fillna(False).to_numpy() & holder
        rec[dose] = eq(d, 66) & holder
    if o["H1b"] or o["DX2"]:
        def dt(code):
            dd, mm, yy = (c[f"IM6{code}{x}"] for x in "DMY")
            ok = dd.between(1, 31) & mm.between(1, 12) & yy.between(2015, 2021)
            return pd.to_datetime(dict(year=yy.where(ok), month=mm.where(ok), day=dd.where(ok)), errors="coerce")
        h, p = dt("H0"), dt("PENTA1")
        bad = (h == p) if o["H1b"] else (h >= p)   # DX2 (post-hoc): also HepB0 dated after Penta1
        card["HepB0"] &= ~((h.notna() & bad).to_numpy())
    nh = ~holder
    # simple recall items (non-holders)
    for dose, cond in {"BCG": eq(c.IM14, 1), "OPV0": eq(c.IM16, 1) & eq(c.IM17, 1), "IPV": eq(c.IM19, 1),
                       "HepB0": eq(c.IM15, 1) | eq(c.IM15, 2), "YF": eq(c.IM27, 1), "MenA": eq(c.IM27A, 1),
                       "MCV1": eq(c.IM26, 1)}.items():
        rec[dose] |= nh & cond
    rec["MCV2"] |= nh & eq(c.IM26, 1) & c.IM26A.between(2, 7).to_numpy()
    # series with counts
    for name, ever, cnt in [("OPV", "IM16", "IM18"), ("Penta", "IM20", "IM21"), ("PCV", "IM22", "IM23")]:
        e = eq(c[ever], 1)
        n = c[cnt].copy()
        known = n.between(1, 7)
        if name == "OPV" and not o["O1b"]:
            n = n.where(~(known & eq(c.IM17, 1)), n - 1)
        n = n.where(known)
        for k in (1, 2, 3):
            got = e & (n >= k).fillna(False).to_numpy()
            if k == 1 and not o["K2b"]:
                if name == "OPV" and o["DX1"]:
                    got |= e & ~known.to_numpy()  # DX1 (post-hoc): dose 1 only if count unknown
                else:
                    got |= e  # mics2vcqi: dose 1 credited whenever "ever" = yes
            rec[f"{name}{k}"] |= nh & got
    # campaigns (mother's report), REP p.188
    if not o["C1b"]:
        camp = lambda *v: np.logical_or.reduce([eq(c[x], 1) for x in v])
        rec["YF"] |= camp("IM8B", "IM8E", "IM12B")
        rec["MenA"] |= camp("IM8C", "IM12C")
        polio_routine = np.logical_or.reduce([card[x] | rec[x] for x in ["OPV0", "OPV1", "OPV2", "OPV3"]])
        rec["OPV1"] |= camp("IM8A", "IM12A") & ~polio_routine
        meas_routine = card["MCV1"] | rec["MCV1"] | card["MCV2"] | rec["MCV2"]
        rec["MCV1"] |= camp("IM8D", "IM12D") & ~meas_routine
    # later-dose credit
    for series in (["OPV1", "OPV2", "OPV3"], ["Penta1", "Penta2", "Penta3"], ["PCV1", "PCV2", "PCV3"], ["MCV1", "MCV2"]):
        for j in range(len(series)):
            for k in range(j + 1, len(series)):
                card[series[j]] |= card[series[k]]          # VCQI-S: card tick on earlier dose
                if o["L1b"]:
                    rec[series[j]] |= rec[series[k]]        # VCQI-R: fill recall holes
    return card, rec, holder


def compute(c, w, o):
    card, rec, holder = evidence(c, o)
    either = {d: card[d] | rec[d] for d in card}
    W = w.sum()
    out = {}
    def put(name, r, m, e):
        out[name] = (100 * w[r].sum() / W, 100 * w[m].sum() / W, 100 * w[e].sum() / W)
    for d in ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HepB0", "Penta1", "Penta2", "Penta3",
              "PCV1", "PCV2", "PCV3", "MCV1", "YF", "MenA"]:
        put(d, card[d], either[d] & ~card[d], either[d])
    def combo(lst):
        return (np.logical_and.reduce([card[x] for x in lst]),
                np.logical_and.reduce([rec[x] & ~card[x] for x in lst]),
                np.logical_and.reduce([either[x] for x in lst]))
    put("OPV3+IPV", *combo(["OPV3", "IPV"]))
    put("Basic", *combo(["BCG", "OPV3", "Penta3", "MCV1"]))
    l1 = ["BCG", "OPV3", "IPV", "Penta3", "PCV3", "YF", "MenA", "MCV1"] + ([] if o["F1b"] else ["OPV0", "HepB0"])
    put("All1YL", *combo(l1))
    anyl = ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HepB0", "Penta1", "Penta2", "Penta3",
            "PCV1", "PCV2", "PCV3", "MCV1", "YF", "MenA"]
    none = ~np.logical_or.reduce([either[x] for x in anyl])
    put("NoVacc", none & holder, none & ~holder, none)
    none2 = ~np.logical_or.reduce([either[x] for x in anyl if x not in ("OPV0", "HepB0")])
    put("NoVacc_exclBirthDoses (diagnostic)", none2 & holder, none2 & ~holder, none2)
    nums = {d: {"w_records": float(w[card[d]].sum()), "w_either": float(w[either[d]].sum())} for d in card}
    cardany = np.logical_or.reduce([card[x] for x in anyl])
    pubholder = c.IM5.isin([1, 2, 3]).to_numpy() | (holder & cardany)  # matches published 3,163 split
    return out, {"weighted_N": float(W), "weighted_holders": float(w[holder].sum()),
                 "weighted_holders_IM5_1to3_or_card_evidence": float(w[pubholder].sum()),
                 "weighted_nonholders_complement": float(w[~pubholder].sum()),
                 "weighted_nonholders": float(w[~holder].sum()), "unweighted_N": int(len(c)),
                 "unweighted_holders": int(holder.sum()), "positive_weight": int((w > 0).sum()),
                 "zero_weight": int((w == 0).sum()), "missing_weight": int(np.isnan(w).sum())}, nums


BASE = dict(K1b=False, K2b=False, O1b=False, L1b=False, C1b=False, H1b=False, F1b=False, DX1=False, DX2=False)
RUNS = {"PRIMARY": {}, "K1b": {"K1b": True}, "K2b": {"K2b": True}, "O1b": {"O1b": True}, "L1b": {"L1b": True},
        "C1b": {"C1b": True}, "H1b": {"H1b": True}, "F1b": {"F1b": True},
        # post-hoc diagnostics, added AFTER seeing primary results; never replace PRIMARY
        "DX1": {"DX1": True}, "DX2": {"DX2": True}, "DX1+DX2": {"DX1": True, "DX2": True}}
done = df.UF17 == 1
coh = df[done & df.CAGE.between(12, 23)].reset_index(drop=True)
cohM = coh[coh.survey == 0].reset_index(drop=True)
rows, meta = [], {}
for rid, ov in RUNS.items():
    o = {**BASE, **ov}
    res, info, nums = compute(coh, coh.chweight.to_numpy(), o)
    meta[rid] = {"options": o, **info}
    for ind, (r, m, e) in res.items():
        rows.append({"run": rid, "weight": "chweight", "sample": "MICS+NICS", "indicator": ind,
                     "records": r, "mothers_report": m, "either": e})
    if rid == "PRIMARY":
        meta[rid]["weighted_numerators"] = nums
for rid, w, c, samp in [("W1b", "chweightMICS", cohM, "MICS only"), ("W1c", "unweighted", coh, "MICS+NICS"),
                        ("W1d", "chweight", cohM, "MICS only")]:
    ww = np.ones(len(c)) if w == "unweighted" else c[w].to_numpy()
    res, info, _ = compute(c, ww, BASE)
    meta[rid] = {"weight": w, "sample": samp, **info}
    for ind, (r, m, e) in res.items():
        rows.append({"run": rid, "weight": w, "sample": samp, "indicator": ind, "records": r, "mothers_report": m, "either": e})
R = pd.DataFrame(rows)
for i, col in enumerate(["records", "mothers_report", "either"]):
    R[f"pub_{col}"] = R.indicator.map(lambda x: PUB.get(x, PUB["NoVacc"] if x.startswith("NoVacc") else (None, None, None))[i])
    R[f"diff_{col}"] = R[col] - R[f"pub_{col}"]
    R[f"match01_{col}"] = (R[col].round(1) - R[f"pub_{col}"]).abs() <= 0.1 + 1e-9
R.to_csv(os.path.join(outdir, "tc11_results.csv"), index=False)
json.dump(meta, open(os.path.join(outdir, "tc11_run_meta.json"), "w"), indent=1, default=float)
pd.set_option("display.width", 250)
p = R[R.run == "PRIMARY"][["indicator", "records", "pub_records", "mothers_report", "pub_mothers_report", "either", "pub_either", "diff_either"]]
print(p.round(2).to_string(index=False))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("weighted_numerators", "options")} for k, v in meta.items()}, indent=0, default=float)[:3000])
