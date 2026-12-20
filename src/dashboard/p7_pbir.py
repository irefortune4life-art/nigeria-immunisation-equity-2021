"""Shared helpers for generating PBIR (Power BI enhanced report format) visual files and validating them against the
JSON schemas extracted from the installed Power BI Desktop (tools/pbir_schemas_desktop_2.160). No data logic here."""
import hashlib
import json
import os

from jsonschema import Draft7Validator
from referencing import Registry, Resource

VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.16.0/schema.json"
DARK, GREY, BLUE, ORANGE, WARN = "#1A1A1A", "#5F6B7A", "#1F4E79", "#C55A11", "#7A3E00"


def vid(s):
    return hashlib.sha1(s.encode()).hexdigest()[:20]


def lit(v):
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}}


def colour(hexv):
    return {"solid": {"color": lit(hexv)}}


def col(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def meas(entity, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def projection(field, entity, prop, display=None):
    p = {"field": field, "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    return p


def in_filter(name, entity, prop, values):
    a = entity[0].lower()
    return {"name": name, "field": col(entity, prop), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": a, "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": a}}, "Property": prop}}],
                                                       "Values": [[{"Literal": {"Value": "'" + str(v).replace("'", "''") + "'"}}] for v in values]}}}]},
            "howCreated": "User"}


def title(text, size=11, color=DARK):
    return [{"properties": {"show": lit(True), "text": lit(text), "fontSize": lit(size), "fontColor": colour(color),
                            "bold": lit(True), "titleWrap": lit(True)}}]


def container(key, x, y, w, h, z, visual, filters=None):
    c = {"$schema": VC, "name": vid(key), "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}, "visual": visual}
    if filters:
        c["filterConfig"] = {"filters": filters}
    return key, c


def style(size=11, bold=False, color=DARK):
    s = {"fontSize": f"{size}pt", "color": color}
    if bold:
        s["fontWeight"] = "bold"
    return s


def para(runs, align="left"):
    return {"textRuns": [{"value": t, "textStyle": s} for t, s in runs], "horizontalTextAlignment": align}


def textbox(paragraphs, background=None, border=False):
    v = {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]}, "drillFilterOtherVisuals": True}
    vco = {}
    if background:
        vco["background"] = [{"properties": {"show": lit(True), "color": colour(background), "transparency": lit(0)}}]
    if border:
        vco["border"] = [{"properties": {"show": lit(True), "color": colour("#D0D7DE")}}]
    if vco:
        v["visualContainerObjects"] = vco
    return v


def error_bars(value_ref="FactEstimate.Estimate Value", width=2):
    """Error bars in the exact form Power BI Desktop 2.160 saved for Page 1 (absolute bounds from the stored CI measures)."""
    return [{"properties": {"enabled": lit(True), "barWidth": lit(width)}, "selector": {"metadata": value_ref}},
            {"properties": {"errorRange": {"kind": "ErrorRange", "explicit": {
                "isRelative": lit(False),
                "lowerBound": {"expr": meas("FactEstimate", "CI Lower Value")},
                "upperBound": {"expr": meas("FactEstimate", "CI Upper Value")}}}},
             "selector": {"data": [{"dataViewWildcard": {"matchingOption": 0}}], "metadata": value_ref, "highlightMatching": 1}}]


def bar_chart(indicators_title, axis_title, colour_hex=BLUE, label_precision=1):
    return {"visualType": "clusteredBarChart",
            "query": {"queryState": {"Category": {"projections": [projection(col("DimIndicator", "ShortName"), "DimIndicator", "ShortName", "Indicator")]},
                                     "Y": {"projections": [projection(meas("FactEstimate", "Estimate Value"), "FactEstimate", "Estimate Value", "Estimate (%)")]}},
                      "sortDefinition": {"sort": [{"field": col("DimIndicator", "ShortName"), "direction": "Ascending"}], "isDefaultSort": False}},
            "objects": {"valueAxis": [{"properties": {"start": lit(0), "end": lit(100), "showAxisTitle": lit(True), "titleText": lit(axis_title)}}],
                        "categoryAxis": [{"properties": {"showAxisTitle": lit(False)}}],
                        "labels": [{"properties": {"show": lit(True), "labelPrecision": {"expr": {"Literal": {"Value": f"{label_precision}L"}}},
                                                     "labelPosition": lit("InsideBase"), "color": colour("#FFFFFF")}}],
                        "dataPoint": [{"properties": {"fill": colour(colour_hex)}}],
                        "error": error_bars()},
            "visualContainerObjects": {"title": title(indicators_title, 11)},
            "drillFilterOtherVisuals": True}


def registry(schema_dir):
    res = []
    for fn in os.listdir(schema_dir):
        s = json.load(open(os.path.join(schema_dir, fn), encoding="utf-8"))
        res.append((s["$id"], Resource.from_contents(s)))
    return Registry().with_resources(res)


def validate(objs, schema_dir):
    reg = registry(schema_dir)
    errors = {}
    for key, obj in objs:
        sch = reg.get_or_retrieve(obj["$schema"]).value.contents
        errs = [f"{'/'.join(map(str, e.absolute_path))}: {e.message[:200]}" for e in Draft7Validator(sch, registry=reg).iter_errors(obj)]
        if errs:
            errors[key] = errs
    return errors
