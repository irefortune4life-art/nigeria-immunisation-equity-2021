"""Extract the variable-level data dictionary for Nigeria MICS 2021 from the
public IHSN DDI metadata (JSON export). Reads the original file only; writes
a new CSV to outputs/. Counts come from the metadata publisher (var_sumstat),
not from the microdata, which has not been acquired.

Usage: python -I 01_extract_mics_dictionary.py <metadata.json> <out.csv>
"""
import csv
import json
import sys

src, out = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
files = {f["file_id"]: f["file_name"] for f in d["data_files"]}

rows = []
for v in d["variables"]:
    stats = {s["type"]: s["value"] for s in (v.get("var_sumstat") or []) if s.get("type")}
    cats = v.get("var_catgry") or []
    cat_txt = "; ".join(f'{c.get("value")}={c.get("labl")}' for c in cats[:40])
    rows.append({
        "file_id": v.get("fid") or v.get("file_id"),
        "file_name": files.get(v.get("fid") or v.get("file_id"), ""),
        "variable": v.get("name"),
        "label": (v.get("labl") or "").strip(),
        "format_type": (v.get("var_format") or {}).get("type"),
        "interval": v.get("var_intrvl"),
        "decimals": v.get("var_dcml"),
        "width": v.get("loc_width"),
        "valid_n_metadata": stats.get("vald"),
        "invalid_n_metadata": stats.get("invd"),
        "min_metadata": stats.get("min"),
        "max_metadata": stats.get("max"),
        "n_categories": len(cats),
        "categories": cat_txt,
        "question_text": (v.get("var_qstn_qstnlit") or "").strip(),
        "universe": (v.get("var_universe") or "").strip(),
    })

with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows)} variables to {out}")
