"""Phase 7 Stage 4: generate Page 2 (National Immunisation Coverage) as PBIR files in a staging folder, schema-validated
against the PBIR schemas from the installed Power BI Desktop. Uses only validated model fields and existing display
measures; no DAX and no model change. Age groups are never mixed within a chart.
Usage: python -I 25_phase7_build_page2.py <project_dir> <schema_dir> <stage_dir>
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p7_pbir import (BLUE, DARK, GREY, WARN, bar_chart, col, container, in_filter, lit, para, projection, style, textbox,
                     title, validate, vid)

proj, schema_dir, stage = sys.argv[1:4]
PAGE = "ReportSection7995d5694fc6577a98da"   # "2 National Coverage"
REPORT = os.path.join(proj, "outputs", "phase7", "powerbi", "pbip", "NigeriaImmunisationEquity.Report", "definition")
SINGLE_1223 = ["BCG", "OPV0", "OPV1", "OPV2", "OPV3", "IPV", "HEPB0", "PENTA1", "PENTA2", "PENTA3", "PCV1", "PCV2", "PCV3", "MCV1", "YF", "MENA"]
COMBINED_1223 = ["OPV3_IPV", "BASIC", "ALL1YL"]
AGE_2435 = ["MCV2", "ALLANTIGENS"]
TABLE_IDS = SINGLE_1223 + COMBINED_1223 + ["NOVACC"] + AGE_2435
NOTE_IDS = ["OPV1", "OPV3_IPV", "HEPB0", "ALL1YL", "ALLANTIGENS", "NOVACC"]

V = []
V.append(container("p2_title", 20, 2, 1240, 64, 1, textbox([
    para([("National immunisation coverage, Nigeria 2021", style(20, True, DARK))]),
    para([("Combined estimates (vaccination card or mother's/caretaker's report) with 95% confidence intervals | age group shown for every indicator", style(11, False, GREY))])])))
V.append(container("p2_banner", 20, 68, 1240, 28, 2, textbox([
    para([("Historical survey data: ", style(10.5, True, WARN)),
          ("2021 survey estimates, not current (2026) coverage. Most indicators refer to children aged 12-23 months; MCV2 and 'all antigens' refer to children aged 24-35 months.", style(10.5, False, WARN))])],
    background="#FCEBD9")))
V.append(container("p2_chart_single_1223", 20, 104, 820, 540, 3,
                   bar_chart("Single antigens, children aged 12-23 months (bar = estimate; line = 95% CI). OPV1 and HepB0: see methods notes below",
                             "% of all children aged 12-23 months"),
                   [in_filter(vid("f_p2_single"), "DimIndicator", "IndicatorID", SINGLE_1223)]))
V.append(container("p2_chart_combined_1223", 860, 104, 400, 265, 4,
                   bar_chart("Combined schedules, children aged 12-23 months", "% of children 12-23 months"),
                   [in_filter(vid("f_p2_comb"), "DimIndicator", "IndicatorID", COMBINED_1223)]))
V.append(container("p2_chart_2435", 860, 379, 400, 265, 5,
                   bar_chart("Children aged 24-35 months", "% of children 24-35 months", colour_hex="#5B8DB8"),
                   [in_filter(vid("f_p2_2435"), "DimIndicator", "IndicatorID", AGE_2435)]))
tbl = {"visualType": "tableEx",
       "query": {"queryState": {"Values": {"projections": [
           projection(col("DimIndicator", "ShortName"), "DimIndicator", "ShortName", "Indicator"),
           projection(col("FactEstimate", "AgeGroup"), "FactEstimate", "AgeGroup", "Age group"),
           projection(col("FactEstimate", "Estimate"), "FactEstimate", "Estimate", "Estimate %"),
           projection(col("FactEstimate", "CI95_Lower"), "FactEstimate", "CI95_Lower", "95% CI low"),
           projection(col("FactEstimate", "CI95_Upper"), "FactEstimate", "CI95_Upper", "95% CI high"),
           projection(col("FactEstimate", "UnweightedN"), "FactEstimate", "UnweightedN", "n"),
           projection(col("FactEstimate", "WeightedDenominator"), "FactEstimate", "WeightedDenominator", "Weighted n"),
           projection(col("FactEstimate", "UnknownStatusN"), "FactEstimate", "UnknownStatusN", "Unknown status n"),
           projection(col("FactEstimate", "PublishedValue"), "FactEstimate", "PublishedValue", "Published %"),
           projection(col("FactEstimate", "DiffFromPublished_pp"), "FactEstimate", "DiffFromPublished_pp", "Diff. (pp)")]}},
                 "sortDefinition": {"sort": [{"field": col("DimIndicator", "ShortName"), "direction": "Ascending"}], "isDefaultSort": False}},
       "objects": {"total": [{"properties": {"totals": lit(False)}}],
                   "values": [{"properties": {"fontSize": lit(9)}}], "columnHeaders": [{"properties": {"fontSize": lit(9), "wordWrap": lit(True)}}]},
       "visualContainerObjects": {"title": title("National estimates: 95% CI, sample size and comparison with the published MICS 2021 table (TC.1.1)", 10)},
       "drillFilterOtherVisuals": True}
V.append(container("p2_table_estimates", 20, 656, 1240, 540, 6, tbl, [in_filter(vid("f_p2_table"), "DimIndicator", "IndicatorID", TABLE_IDS)]))
notes = {"visualType": "tableEx",
         "query": {"queryState": {"Values": {"projections": [
             projection(col("DimIndicator", "ShortName"), "DimIndicator", "ShortName", "Indicator"),
             projection(col("DimIndicator", "MethodsNote"), "DimIndicator", "MethodsNote", "Methods note / known discrepancy")]}},
                   "sortDefinition": {"sort": [{"field": col("DimIndicator", "ShortName"), "direction": "Ascending"}], "isDefaultSort": False}},
         "objects": {"total": [{"properties": {"totals": lit(False)}}],
                     "values": [{"properties": {"fontSize": lit(8), "wordWrap": lit(True)}}], "columnHeaders": [{"properties": {"fontSize": lit(8)}}]},
         "visualContainerObjects": {"title": title("Methods notes and known discrepancies (approved Option A notes; issues #8, #36-#39, #47)", 10)},
         "drillFilterOtherVisuals": True}
V.append(container("p2_table_notes", 20, 1206, 1240, 180, 7, notes, [in_filter(vid("f_p2_notes"), "DimIndicator", "IndicatorID", NOTE_IDS)]))
V.append(container("p2_footer", 20, 1396, 1240, 120, 8, textbox([
    para([("How to read this page. ", style(8.5, True, DARK)),
          ("Coverage = % of all children in the age group with the dose recorded on a vaccination card or reported by the mother/caretaker (the combined 'either source' estimate of MICS table TC.1.1). "
           "The split by source (records vs mother's report) is not part of the validated dashboard dataset and is not shown. Unknown status is counted as not vaccinated; "
           "unknown-status counts are shown where they were assessed (Penta1, Penta3, MCV1) and blank elsewhere. 'No vaccinations' = no evidence of any routine antigen; "
           "it is not the same as zero-dose (no Penta1; page 3). 'Published %' = MICS 2021 report table TC.1.1 (24-35 months for MCV2 and all antigens); differences are explained in the methods notes.", style(8.5, False, GREY))]),
    para([("Source: Nigeria MICS6/NICS 2021 (NBS/UNICEF); project analysis of the survey microdata. Weighted estimates; 95% CIs by Taylor linearisation accounting for strata and clusters (logit-transformed). "
           "Weighted n uses normalised survey weights and is not a population count. Survey year 2021; not current coverage. Full methods: page 6.", style(8.5, False, GREY))])])))

charts = ["p2_chart_single_1223", "p2_chart_combined_1223", "p2_chart_2435"]
page = json.load(open(os.path.join(REPORT, "pages", PAGE, "page.json"), encoding="utf-8"))
# taller page that scrolls as a whole (fit to width), so no visual has to scroll internally and nothing is hidden
page["displayOption"], page["height"], page["width"] = "FitToWidth", 1530, 1280
page["filterConfig"] = {"filters": [in_filter(vid("p2_pf_domain"), "DimDomain", "DomainKey", ["NAT"]),
                                    in_filter(vid("p2_pf_analysis"), "DimAnalysis", "AnalysisID", ["PRIMARY"])]}
# a bar click must not blank the other charts (each chart is fixed to its own indicator set); tables may filter
page["visualInteractions"] = [{"source": vid(a), "target": vid(b), "type": "NoFilter"} for a in charts for b in charts if a != b]

errors = validate([("page.json", page)] + V, schema_dir)
names = [c["name"] for _, c in V]
assert len(set(names)) == len(names)
for k, c in V:
    p = c["position"]
    assert p["x"] + p["width"] <= page["width"] and p["y"] + p["height"] <= page["height"], k
if errors:
    print(json.dumps(errors, indent=1))
    sys.exit(1)
out = os.path.join(stage, PAGE)
if os.path.exists(out):
    shutil.rmtree(out)
os.makedirs(os.path.join(out, "visuals"))
json.dump(page, open(os.path.join(out, "page.json"), "w", encoding="utf-8", newline="\n"), indent=2)
for k, c in V:
    os.makedirs(os.path.join(out, "visuals", c["name"]))
    json.dump(c, open(os.path.join(out, "visuals", c["name"], "visual.json"), "w", encoding="utf-8", newline="\n"), indent=2)
json.dump({k: {"name": c["name"], "type": c["visual"]["visualType"], "position": c["position"]} for k, c in V},
          open(os.path.join(stage, "page2_visual_index.json"), "w"), indent=2)
print("schema validation: PASS for page.json and", len(V), "visuals")
for k, c in V:
    print(f"  {k:24} {c['visual']['visualType']:18} {c['name']}")
