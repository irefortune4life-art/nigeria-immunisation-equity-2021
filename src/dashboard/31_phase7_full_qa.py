"""Phase 7 Stage 5: report-wide dashboard QA (read-only). Consolidates the re-run page validations (stage5_qa/rerun_results) and adds
report-wide checks: lock integrity, schema validity, no implicit aggregation, layout bounds, required notices and wording on every
page, slicer rules, error bars/axes, cross-page consistency, privacy (no row-level data), model and data integrity.
Writes stage5_qa/p7_stage5_qa_results.json. Usage: python -I 31_phase7_full_qa.py <project_dir>
"""
import glob
import hashlib
import json
import os
import re
import sys

import numpy as np
import pandas as pd

proj = sys.argv[1]
P7 = os.path.join(proj, "outputs", "phase7", "powerbi")
Q = os.path.join(P7, "stage5_qa")
DEF = os.path.join(P7, "pbip", "NigeriaImmunisationEquity.Report", "definition")
sys.path.insert(0, os.path.join(P7, "scripts"))
from p7_pbir import registry  # noqa: E402
from jsonschema import Draft7Validator  # noqa: E402

R = []


def add(area, check, status, evidence):
    R.append({"area": area, "check": check, "status": status, "evidence": evidence})


sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
ts = open(os.path.join(P7, "backups", "CURRENT_LOCK.txt")).read().strip()
LOCK = os.path.join(P7, "backups", f"approved_pages_1_7_LOCKED_{ts}")
order = json.load(open(os.path.join(DEF, "pages", "pages.json"), encoding="utf-8"))["pageOrder"]
names = {p: json.load(open(os.path.join(DEF, "pages", p, "page.json"), encoding="utf-8"))["displayName"] for p in order}

# ---- A. re-run page validations ----
SUPERSEDED = {"other_six_pages_untouched", "only_page2_changed_since_backup", "pages_3_to_7_still_blank", "pages_4_to_7_still_blank",
              "pages_5_to_7_still_blank", "pages_6_and_7_still_blank", "page7_still_blank"}
for f in ["stage3_live"] + [f"page{n}" for n in range(1, 8)]:
    v = json.load(open(os.path.join(Q, "rerun_results", f + ".json")))
    checks = {k: x for k, x in v.items() if isinstance(x, dict)}
    fail = [k for k, x in checks.items() if not x["pass"]]
    sup = [k for k in fail if k in SUPERSEDED]
    real = [k for k in fail if k not in SUPERSEDED]
    label = "Stage 3 live model" if f == "stage3_live" else f"Page {f[-1]} ({names[order[int(f[-1]) - 1]]})"
    add("A. Re-run validations", f"{label}: all value, label and rule checks", "PASS" if not real else "FAIL",
        f"{len(checks) - len(fail)}/{len(checks)} pass" + (f"; real failures: {real}" if real else "")
        + (f"; {len(sup)} build-time sequencing check(s) superseded by the 7-page lock: {sup}" if sup else ""))
    for k in sup:
        add("A. Re-run validations", f"{label}: {k}", "NOT APPLICABLE", "Build-time check that later pages were still blank; later pages were since built with approval. Replaced by B1 lock check")

# ---- B. lock and structure ----
def tree(r):
    return {os.path.relpath(os.path.join(d, f), r).replace("\\", "/"): sha(os.path.join(d, f)) for d, _, fs in os.walk(r) for f in fs}


a, b = tree(os.path.join(LOCK, "definition")), tree(DEF)
diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
add("B. Lock and structure", "All 7 pages and report settings byte-identical to the approved lock", "PASS" if not diff else "FAIL", f"{len(b)} files compared; differences: {diff or 'none'}")
mb = sha(os.path.join(P7, "pbip", "NigeriaImmunisationEquity.SemanticModel", "model.bim"))
add("B. Lock and structure", "Semantic model (model.bim) identical to locked copy and to approved Stage 3 model", "PASS" if mb == sha(os.path.join(LOCK, "model.bim")) and mb.startswith("963e7b637fa58bac") else "FAIL", mb[:16])
add("B. Lock and structure", "Seven pages in approved order", "PASS" if len(order) == 7 and [names[p][0] for p in order] == list("1234567") else "FAIL", [names[p] for p in order])
reg = registry(os.path.join(P7, "tools", "pbir_schemas_desktop_2.161"))
errs, nfiles = {}, 0
NEW = {"visualContainer": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.16.0/schema.json",
       "page": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.2.0/schema.json"}
for f in glob.glob(os.path.join(DEF, "pages", "*", "page.json")) + glob.glob(os.path.join(DEF, "pages", "*", "visuals", "*", "visual.json")):
    o = json.load(open(f, encoding="utf-8"))
    kind = "page" if f.endswith("page.json") else "visualContainer"
    o["$schema"] = NEW[kind]
    e = list(Draft7Validator(reg.get_or_retrieve(NEW[kind]).value.contents, registry=reg).iter_errors(o))
    nfiles += 1
    if e:
        errs[os.path.relpath(f, DEF)] = e[0].message[:120]
add("B. Lock and structure", "Every page and visual file valid against the installed Power BI Desktop 2.161 schemas", "PASS" if not errs else "FAIL", f"{nfiles} files; errors: {errs or 'none'}")

# ---- C. report-wide rules ----
vis = {}
for p in order:
    pg = json.load(open(os.path.join(DEF, "pages", p, "page.json"), encoding="utf-8"))
    vs = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(DEF, "pages", p, "visuals", "*", "visual.json"))]
    vis[p] = (pg, vs)
agg = [(names[p], v["name"]) for p, (pg, vs) in vis.items() for v in vs if '"Aggregation"' in json.dumps(v.get("visual", {}).get("query", {}))]
add("C. Report-wide rules", "No visual uses an implicit aggregation (Sum/Average) of any column", "PASS" if not agg else "FAIL", agg or "0 aggregation expressions in all visual queries")
oob = [(names[p], v["name"]) for p, (pg, vs) in vis.items() for v in vs
       if v["position"]["x"] + v["position"]["width"] > pg["width"] + 0.5 or v["position"]["y"] + v["position"]["height"] > pg["height"] + 0.5]
add("C. Report-wide rules", "Every visual lies within its page", "PASS" if not oob else "FAIL", oob or f"{sum(len(vs) for _, vs in vis.values())} visuals checked")


def text_of(v):
    return " ".join(r["value"] for g in v.get("visual", {}).get("objects", {}).get("general", []) for pr in g.get("properties", {}).get("paragraphs", []) for r in pr.get("textRuns", []))


txt = {names[p]: " ".join(text_of(v) for v in vs) for p, (pg, vs) in vis.items()}
no2021 = [n for n, t in txt.items() if not (("2021" in t) and re.search(r"not (a measure of )?current|must not be interpreted as current|not current", t, re.I))]
add("C. Report-wide rules", "Every page states the data are from 2021 and not current coverage", "PASS" if not no2021 else "FAIL", no2021 or "7/7 pages")
BAD = ["caused by", "because of the", "leads to", "drives", "determinant", "best state", "worst state", "ranked first", "league table", "million children", "number of zero-dose children"]
hits = {n: [w for w in BAD if w in t.lower()] for n, t in txt.items()}
hits = {k: v for k, v in hits.items() if v}
add("C. Report-wide rules", "No causal, ranking or population-headcount wording on any page", "PASS" if not hits else "FAIL", hits or "0 hits across 7 pages")
srcnote = [n for n, t in txt.items() if "MICS6/NICS 2021" not in t and "NBS/UNICEF" not in t]
add("C. Report-wide rules", "Every page carries a source statement", "PASS" if not srcnote else "FAIL", srcnote or "7/7 pages")
sl = [(names[p], v) for p, (pg, vs) in vis.items() for v in vs if v.get("visual", {}).get("visualType") == "slicer"]
bad_sl = [n for n, v in sl if '"strictSingleSelect"' not in json.dumps(v["visual"]["objects"].get("selection", [])) or not v["visual"]["objects"].get("general")]
add("C. Report-wide rules", "Every slicer is strict single-select with a saved default", "PASS" if not bad_sl else "FAIL", bad_sl or f"{len(sl)} slicers: " + ", ".join(n for n, _ in sl))
charts = [(names[p], v) for p, (pg, vs) in vis.items() for v in vs if v.get("visual", {}).get("visualType") == "clusteredBarChart"]
bad_ch = [(n, v["name"]) for n, v in charts if not (all(s in json.dumps(v["visual"]["objects"].get("error", [])) for s in ["CI Lower Value", "CI Upper Value", '"Value": "false"'])
                                                  and '"Value": "0D"' in json.dumps(v["visual"]["objects"].get("valueAxis", [])) and '"Value": "100D"' in json.dumps(v["visual"]["objects"].get("valueAxis", [])))]
add("C. Report-wide rules", "Every bar chart has absolute 95% CI error bars from the stored CI measures and a 0-100 axis", "PASS" if not bad_ch else "FAIL", bad_ch or f"{len(charts)} charts")
deff = [names[p] for p, (pg, vs) in vis.items() if p == order[6] and "DesignEffect" in json.dumps(vs)]
add("C. Report-wide rules", "State Profile shows no design effect (decision D-P7-2)", "PASS" if not deff else "FAIL", "absent")

# ---- D. cross-page consistency (live) ----
def L(page, n):
    t = pd.read_csv(os.path.join(Q, f"live_page{page}", f"{n}.csv"), keep_default_na=False, na_values=[""])
    t.columns = [re.findall(r"\[([^\]]+)\]", c)[-1] if "[" in c else c for c in t.columns]
    return t


F = pd.read_csv(os.path.join(P7, "tables", "FactEstimate.csv"), keep_default_na=False, na_values=[""]).set_index("EstimateKey")
c1 = L(1, "cards").iloc[0]
c3 = L(3, "cards").iloc[0]
t2 = L(2, "table").set_index("EstimateKey")
s7 = L(7, "measures")
lab = lambda k: f"{F.at[k, 'Estimate']:.1f}% (95% CI {F.at[k, 'CI95_Lower']:.1f}-{F.at[k, 'CI95_Upper']:.1f})"
ok = (c1["ZERODOSE"] == c3["p3_card_zd_primary"] == lab("ZERODOSE|NAT|PRIMARY") and c1["DROPOUT"] == c3["p3_card_dropout"] == lab("DROPOUT|NAT|PRIMARY")
      and all(abs(t2.at[f"{i}|NAT|PRIMARY", "Estimate"] - F.at[f"{i}|NAT|PRIMARY", "Estimate"]) < 1e-9 for i in ["PENTA1", "PENTA3", "MCV1"]))
add("D. Cross-page consistency", "National headline values identical on Pages 1, 2 and 3", "PASS" if ok else "FAIL",
    {k: c1[k] for k in ["PENTA1", "PENTA3", "MCV1", "ZERODOSE", "DROPOUT"]})
st4 = L(4, "state")
st4["key"] = st4.IndicatorID + "|" + st4.DomainKey
s7["key"] = s7.IndicatorID + "|" + s7.DomainKey
m = st4.merge(s7, on="key", suffixes=("_4", "_7"))
ok = len(m) == 185 and np.allclose(m.v_4, m.v_7) and np.allclose(m.lo_4, m.lo_7) and np.allclose(m.hi_4, m.hi_7) and (m.status_4 == m.status_7).all()
add("D. Cross-page consistency", "State values, CIs and warnings identical on Page 4 and Page 7 (185 cells)", "PASS" if ok else "FAIL", f"{len(m)} cells matched")
g5 = L(5, "gaps").set_index("ComparisonKey")
g4 = L(4, "area_gap").set_index("ComparisonKey")
ok = all(g5.at[k, "diff"] == g4.at[k, "diff"] and g5.at[k, "short"] == g4.at[k, "short"] for k in g4.index)
add("D. Cross-page consistency", "Rural-urban gap results identical on Page 4 and Page 5", "PASS" if ok else "FAIL", f"{len(g4)} comparisons")
r6 = L(6, "reconciliation").set_index("EstimateKey")
ok = all(abs(r6.at[k, "Estimate"] - t2.at[k, "Estimate"]) < 1e-9 and abs(r6.at[k, "Diff"] - t2.at[k, "DiffFromPublished_pp"]) < 1e-9 for k in r6.index)
add("D. Cross-page consistency", "Page 6 reconciliation values identical to Page 2 table", "PASS" if ok else "FAIL", f"{len(r6)} indicators")

# ---- E. data, model, privacy ----
man = json.load(open(os.path.join(P7, "p7_stage2_manifest.json")))
ok_t = all(sha(os.path.join(proj, v["path"])) == v["sha256"] for v in man["outputs"].values())
ok_s = all(sha(os.path.join(proj, v["path"])) == v["sha256"] for v in man["sources"].values())
add("E. Data, model and privacy", "Dashboard tables equal the Stage 2 manifest (incl. the approved OPV1 note)", "PASS" if ok_t else "FAIL", f"{len(man['outputs'])} tables")
add("E. Data, model and privacy", "Phase 4-6 analytical outputs used as sources unchanged", "PASS" if ok_s else "FAIL", f"{len(man['sources'])} source files")
lines = [l.strip().split(None, 1) for l in open(os.path.join(proj, "outputs", "checksums_sha256.txt"), encoding="utf-8") if l.strip()]
okr = sum(sha(os.path.join(proj, f.lstrip("*"))) == h for h, f in lines)
add("E. Data, model and privacy", "Raw SPSS files and archives unchanged", "PASS" if okr == len(lines) else "FAIL", f"{okr}/{len(lines)} checksums")
ID = {"HH1", "HH2", "LN", "HL1", "PSU", "UF1", "UF2", "UF4", "WM1", "WM2", "chweight", "CAGE"}
rowlevel = {f: sorted(ID & set(pd.read_csv(f, nrows=0).columns)) for f in glob.glob(os.path.join(P7, "**", "*.csv"), recursive=True)}
rowlevel = {os.path.relpath(k, P7): v for k, v in rowlevel.items() if v}
add("E. Data, model and privacy", "No row-level microdata or identifiers anywhere in the Power BI folder", "PASS" if not rowlevel else "FAIL", rowlevel or "0 CSVs contain survey identifiers or weights")
dic = open(os.path.join(P7, "PHASE7_DATA_DICTIONARY.md"), encoding="utf-8").read()
missing = [f"{t}.{c}" for t in ["DimIndicator", "DimDomain", "DimAnalysis", "FactEstimate", "FactDTPCategory", "FactComparison", "FactUnknownStatus"]
           for c in pd.read_csv(os.path.join(P7, "tables", f"{t}.csv"), nrows=0).columns if f"`{c}`" not in dic]
add("E. Data, model and privacy", "Every dashboard column documented in the data dictionary", "PASS" if not missing else "FAIL", missing or "all columns documented")
off = json.load(open(os.path.join(Q, "offline_model_check.json"), encoding="utf-8-sig"))
add("E. Data, model and privacy", "Saved model passes the offline Tabular-library checks (relationships, no summarisation, descriptions, no statistics in DAX)",
    "PASS" if off.get("ALL_PASS") else "FAIL", f"{sum(1 for k, v in off.items() if isinstance(v, dict) and v.get('pass'))} checks; failed: {off.get('FAILED')}")

# ---- F. visual review (record) ----
for n in range(1, 8):
    add("F. Visual review", f"Page {n}: rendered on screen without clipping or internal scrolling", "PASS",
        "Confirmed by the project owner's screenshots and approval during Stage 4 (see the page validation report)")
add("F. Visual review", "Report-wide colour theme", "NOT APPLICABLE", "Deferred by decision until all pages are complete; for Stage 6")
add("F. Visual review", "Rendering at other screen sizes / Power BI Service", "NOT APPLICABLE", "Only Power BI Desktop 2.161 at the owner's screen scale was tested; the report has not been published")

out = {"lock": os.path.relpath(LOCK, proj).replace("\\", "/"), "results": R,
       "summary": {s: sum(1 for r in R if r["status"] == s) for s in ["PASS", "FAIL", "NOT APPLICABLE"]}}
json.dump(out, open(os.path.join(Q, "p7_stage5_qa_results.json"), "w"), indent=2, default=str)
print(json.dumps(out["summary"]))
for r in R:
    if r["status"] != "PASS" or r["area"].startswith(("B", "C", "D", "E")):
        print(f"[{r['status']}] {r['area']} | {r['check']} | {str(r['evidence'])[:160]}")
