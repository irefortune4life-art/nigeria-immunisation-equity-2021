"""Phase 7 Stage 4: validate Page 2 (National Coverage).
Mode "queries": writes DAX replicas of every data visual (same measures/columns, page and visual filters).
Mode "check":  static checks of the saved report files (only Page 2 changed since the pre-Page-2 backup; Page 1 still as
               approved; visuals/fields/filters/error bars/axes; no chart mixes age groups) + live replica values vs CSVs.
Usage: python -I 25d_phase7_validate_page2.py <project_dir> queries|check <out_dir>
"""
import glob
import hashlib
import json
import os
import re
import sys

import numpy as np
import pandas as pd

proj, mode, outdir = sys.argv[1:4]
P7 = os.path.join(proj, "outputs", "phase7", "powerbi")
DEF = os.path.join(P7, "pbip", "NigeriaImmunisationEquity.Report", "definition")
PAGE, PAGE1 = "ReportSection7995d5694fc6577a98da", "ReportSection9eb8cf893720512b8f86"
STAGE = os.path.join(P7, "stage4_page2_staging")
FILT = 'DimDomain[DomainKey] = "NAT", DimAnalysis[AnalysisID] = "PRIMARY"'
SETS = {"p2_chart_single_1223": ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HEPB0", "PENTA1", "PENTA2", "PENTA3", "PCV1", "PCV2", "PCV3", "MCV1", "YF", "MENA"],
        "p2_chart_combined_1223": ["OPV3_IPV", "BASIC", "ALL1YL"], "p2_chart_2435": ["MCV2", "ALLANTIGENS"]}
TABLE_IDS = SETS["p2_chart_single_1223"] + SETS["p2_chart_combined_1223"] + ["NOVACC"] + SETS["p2_chart_2435"]
NOTE_IDS = ["OPV1", "OPV3_IPV", "HEPB0", "ALL1YL", "ALLANTIGENS", "NOVACC"]
os.makedirs(outdir, exist_ok=True)


def treat(ids):
    return "TREATAS({" + ", ".join(f'"{i}"' for i in ids) + "}, DimIndicator[IndicatorID])"


if mode == "queries":
    q = {k: "EVALUATE CALCULATETABLE(SUMMARIZECOLUMNS(DimIndicator[IndicatorID], DimIndicator[ShortName], \"v\", [Estimate Value], "
            f"\"lo\", [CI Lower Value], \"hi\", [CI Upper Value]), {FILT}, {treat(ids)})" for k, ids in SETS.items()}
    q["table"] = ("EVALUATE CALCULATETABLE(SELECTCOLUMNS(FactEstimate, \"EstimateKey\", FactEstimate[EstimateKey], \"ShortName\", RELATED(DimIndicator[ShortName]), "
                  "\"AgeGroup\", FactEstimate[AgeGroup], \"Estimate\", FactEstimate[Estimate], \"CI95_Lower\", FactEstimate[CI95_Lower], \"CI95_Upper\", FactEstimate[CI95_Upper], "
                  "\"UnweightedN\", FactEstimate[UnweightedN], \"WeightedDenominator\", FactEstimate[WeightedDenominator], \"UnknownStatusN\", FactEstimate[UnknownStatusN], "
                  f"\"PublishedValue\", FactEstimate[PublishedValue], \"DiffFromPublished_pp\", FactEstimate[DiffFromPublished_pp]), {FILT}, {treat(TABLE_IDS)})")
    q["notes"] = (f"EVALUATE CALCULATETABLE(SELECTCOLUMNS(DimIndicator, \"IndicatorID\", DimIndicator[IndicatorID], \"ShortName\", DimIndicator[ShortName], "
                  f"\"MethodsNote\", DimIndicator[MethodsNote]), {treat(NOTE_IDS)})")
    q["page_context"] = f'EVALUATE ROW("Value", CALCULATE([Estimate Value], {FILT}), "Label", CALCULATE([Estimate Label], {FILT}), "Rows", CALCULATE([Rows In Context], {FILT}))'
    json.dump(q, open(os.path.join(outdir, "page2_queries.json"), "w"), indent=2)
    print("queries written:", list(q))
    sys.exit(0)

V, fails = {}, []


def check(name, ok, detail=None):
    V[name] = {"pass": bool(ok), "detail": detail}
    if not ok:
        fails.append(name)


def tree(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace("\\", "/")] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


backup = sorted(glob.glob(os.path.join(P7, "backups", "report_definition_before_page2_*")))[-1]
now, bak = tree(DEF), tree(backup)
pre = f"pages/{PAGE}/"
changed = sorted(k for k in set(now) | set(bak) if not k.startswith(pre) and now.get(k) != bak.get(k))
check("only_page2_changed_since_backup", not changed, changed)
p1 = {k: v for k, v in now.items() if k.startswith(f"pages/{PAGE1}/")}
check("page1_still_as_approved", len([k for k in p1 if k.endswith("visual.json")]) == 12 and all(bak.get(k) == v for k, v in p1.items()), len(p1))
pages = json.load(open(os.path.join(DEF, "pages", "pages.json"), encoding="utf-8"))
blank = {p: len(glob.glob(os.path.join(DEF, "pages", p, "visuals", "*", "visual.json"))) for p in pages["pageOrder"] if p not in (PAGE, PAGE1)}
check("pages_3_to_7_still_blank", len(pages["pageOrder"]) == 7 and all(v == 0 for v in blank.values()), blank)
idx = json.load(open(os.path.join(STAGE, "page2_visual_index.json")))
load = lambda root: {json.load(open(f, encoding="utf-8"))["name"]: json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(root, "visuals", "*", "visual.json"))}
saved, built = load(os.path.join(DEF, "pages", PAGE)), load(os.path.join(STAGE, PAGE))
check("page2_has_exactly_the_8_built_visuals", set(saved) == set(built), {"saved": len(saved), "built": len(built)})


def fields(o):
    qs = o.get("visual", {}).get("query", {}).get("queryState", {})
    return sorted(p["queryRef"] for r in qs.values() for p in r.get("projections", []))


def filtvals(o):
    out = []
    for flt in o.get("filterConfig", {}).get("filters", []):
        if "filter" not in flt:
            continue
        fld = flt["field"].get("Column") or flt["field"].get("Measure") or {}
        out.append((fld.get("Property"), sorted(re.findall(r"\"Value\": \"'([^']+)'\"", json.dumps(flt["filter"])))))
    return sorted(out)


diffs = {n: {"fields": [fields(b), fields(saved[n])], "filters": [filtvals(b), filtvals(saved[n])]}
         for n, b in built.items() if n in saved and (fields(b) != fields(saved[n]) or filtvals(b) != filtvals(saved[n])
                                                      or b["visual"]["visualType"] != saved[n]["visual"]["visualType"])}
check("visual_types_fields_filters_as_built", not diffs, diffs)
pg = json.load(open(os.path.join(DEF, "pages", PAGE, "page.json"), encoding="utf-8"))
pf = filtvals(pg)
check("page_filters_national_primary", pf == [("AnalysisID", ["PRIMARY"]), ("DomainKey", ["NAT"])], pf)
inter = {(i["source"], i["target"], i["type"]) for i in pg.get("visualInteractions", [])}
ch = [idx[k]["name"] for k in SETS]
check("charts_do_not_crossfilter_each_other", all((a, b, "NoFilter") in inter for a in ch for b in ch if a != b), len(inter))
eb, ax = {}, {}
for k in SETS:
    o = saved[idx[k]["name"]]
    e = json.dumps(o["visual"].get("objects", {}).get("error", []))
    eb[k] = "CI Lower Value" in e and "CI Upper Value" in e and '"isRelative": {"expr": {"Literal": {"Value": "false"}}}' in e
    va = json.dumps(o["visual"].get("objects", {}).get("valueAxis", []))
    ax[k] = '"Value": "0D"' in va and '"Value": "100D"' in va
check("error_bars_absolute_from_stored_ci_measures", all(eb.values()), eb)
check("axes_fixed_0_to_100", all(ax.values()), ax)
DI = pd.read_csv(os.path.join(P7, "tables", "DimIndicator.csv"), keep_default_na=False, na_values=[""]).set_index("IndicatorID")
ages = {k: sorted(DI.loc[ids, "DefaultAgeGroup"].unique()) for k, ids in SETS.items()}
check("no_chart_mixes_age_groups", all(len(a) == 1 for a in ages.values()) and ages["p2_chart_2435"] == ["24-35 months"], ages)
tq = fields(saved[idx["p2_table_estimates"]["name"]])
check("table_shows_age_group_ci_n_weighted_n_unknown_published", all(f in tq for f in ["FactEstimate.AgeGroup", "FactEstimate.CI95_Lower", "FactEstimate.CI95_Upper",
      "FactEstimate.UnweightedN", "FactEstimate.WeightedDenominator", "FactEstimate.UnknownStatusN", "FactEstimate.PublishedValue"]), tq)
txt = " ".join(json.dumps(saved[idx[k]["name"]]).lower() for k in ["p2_title", "p2_banner", "p2_footer"])
bad = [w for w in ["caused", "because of", "leads to", "rank", "trend", "million", "number of children"] if w in txt]
check("text_no_causal_ranking_trend_headcount_wording", not bad, bad)


def L(n):
    t = pd.read_csv(os.path.join(outdir, f"{n}.csv"), keep_default_na=False, na_values=[""])
    t.columns = [re.findall(r"\[([^\]]+)\]", c)[-1] if "[" in c else c for c in t.columns]
    return t


F = pd.read_csv(os.path.join(P7, "tables", "FactEstimate.csv"), keep_default_na=False, na_values=[""]).set_index("EstimateKey")
res = {}
for k, ids in SETS.items():
    t = L(k).set_index("IndicatorID")
    res[k] = len(t) == len(ids) and all(abs(t.loc[i, c] - F.loc[f"{i}|NAT|PRIMARY", s]) < 1e-9
                                        for i in ids for c, s in [("v", "Estimate"), ("lo", "CI95_Lower"), ("hi", "CI95_Upper")])
check("chart_values_and_ci_bounds_equal_validated", all(res.values()), res)
T = L("table").set_index("EstimateKey")
cols = ["Estimate", "CI95_Lower", "CI95_Upper", "UnweightedN", "WeightedDenominator", "UnknownStatusN", "PublishedValue", "DiffFromPublished_pp"]
exp = F.loc[[f"{i}|NAT|PRIMARY" for i in TABLE_IDS]]


def same(a, b):
    a, b = pd.to_numeric(a, errors="coerce").to_numpy(float), pd.to_numeric(b, errors="coerce").to_numpy(float)
    return bool(np.all((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) < 1e-9)))


check("table_rows_equal_validated", len(T) == 22 and set(T.index) == set(exp.index) and all(same(T.loc[exp.index, c], exp[c]) for c in cols)
      and bool((T.loc[exp.index, "AgeGroup"] == exp.AgeGroup).all()), {"rows": len(T)})
check("unknown_status_only_where_assessed", set(T[T.UnknownStatusN.notna()].index) == {"PENTA1|NAT|PRIMARY", "PENTA3|NAT|PRIMARY", "MCV1|NAT|PRIMARY"},
      sorted(T[T.UnknownStatusN.notna()].index))
N = L("notes").set_index("IndicatorID")
check("methods_notes_equal_model_text", len(N) == 6 and all(N.loc[i, "MethodsNote"] == DI.loc[i, "MethodsNote"] for i in NOTE_IDS), list(N.index))
pc = L("page_context").iloc[0]
check("no_aggregation_in_page_context", pd.isna(pc.get("Value")) and pd.isna(pc.get("Label")) and int(pc.Rows) == 25, pc.to_dict())
V["ALL_PASS"] = not fails
V["FAILED"] = fails
json.dump(V, open(os.path.join(P7, "p7_stage4_page2_validation.json"), "w"), indent=2, default=str)
print(json.dumps({k: (v["pass"] if isinstance(v, dict) else v) for k, v in V.items()}, indent=1))
