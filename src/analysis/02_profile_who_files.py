"""Profile downloaded WHO immunisation workbooks (read-only).
Writes a JSON profile per sheet: rows, columns, dtypes, missing counts,
exact-duplicate rows, and focus-country / year / antigen summaries.
Original files are opened read-only and never written.

Usage: python -I 02_profile_who_files.py <who_dir> <out_json>
"""
import glob
import json
import os
import sys

import pandas as pd

who_dir, out = sys.argv[1], sys.argv[2]
FOCUS = ["NGA", "GHA", "NER", "TCD", "CMR", "BEN", "ETH", "COD", "KEN", "SEN"]
profile = {}
for path in sorted(glob.glob(os.path.join(who_dir, "*.xlsx"))):
    name = os.path.basename(path)
    sheets = pd.read_excel(path, sheet_name=None)
    profile[name] = {"size_bytes": os.path.getsize(path), "sheets": {}}
    for sname, df in sheets.items():
        p = {
            "rows": int(len(df)),
            "cols": int(df.shape[1]),
            "columns": {c: str(t) for c, t in df.dtypes.items()},
            "missing": {c: int(n) for c, n in df.isna().sum().items()},
            "duplicate_rows": int(df.duplicated().sum()),
        }
        code_col = next((c for c in df.columns if str(c).upper() in ("CODE", "ISO_3_CODE", "ISO3", "COUNTRYCODE", "ISO_CODE")), None)
        p["code_col"] = code_col
        if code_col is not None:
            sub = df[df[code_col].isin(FOCUS)]
            p["focus_rows"] = {k: int(v) for k, v in sub[code_col].value_counts().items()}
            nga = df[df[code_col] == "NGA"]
            for c in df.columns:
                cu = str(c).upper()
                if cu == "YEAR" and len(nga):
                    p["nga_year_range"] = [int(nga[c].min()), int(nga[c].max())]
                if cu in ("ANTIGEN", "COVERAGE_CATEGORY", "INDCODE", "INDICATOR", "SURVEY_NAME", "VACCINE_DESCRIPTION", "DESCRIPTION", "GROUP") and len(nga):
                    vc = nga[c].astype(str).value_counts()
                    p[f"nga_{c}_values"] = {k: int(v) for k, v in vc.head(80).items()}
        p["head"] = df.head(3).astype(str).to_dict(orient="records")
        profile[name]["sheets"][sname] = p
        print(name, sname, p["rows"], "x", p["cols"], "dups", p["duplicate_rows"], flush=True)

with open(out, "w", encoding="utf-8") as fh:
    json.dump(profile, fh, indent=1, ensure_ascii=False, default=str)
