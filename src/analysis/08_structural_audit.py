"""Phase 3 read-only structural audit of every MICS .sav file.

Reads each file (never writes to it). Compares it with the IHSN metadata JSON.
Writes:
  <outdir>/structural_files.csv      one row per file
  <outdir>/structural_variables.csv  one row per variable
  <outdir>/structural_keys.json      uniqueness of candidate identifier sets
Only counts and metadata are written. No record-level data is exported, and no
estimate of any kind is calculated.

Usage: python -I 08_structural_audit.py <sav_dir> <metadata.json> <outdir>
"""
import glob
import hashlib
import json
import os
import sys

import pandas as pd
import pyreadstat

sav_dir, meta_json, outdir = sys.argv[1:4]
os.makedirs(outdir, exist_ok=True)
md = json.load(open(meta_json, encoding="utf-8"))
mfiles = {f["file_name"]: f for f in md["data_files"]}
fid2name = {f["file_id"]: f["file_name"] for f in md["data_files"]}
mvars = {}
for v in md["variables"]:
    st = {s.get("type"): s.get("value") for s in (v.get("var_sumstat") or [])}
    mvars[(fid2name.get(v["file_id"]), v["name"])] = {
        "label": v.get("labl"), "valid": st.get("vald"), "invalid": st.get("invd"),
        "type": (v.get("var_format") or {}).get("type")}

KEYS = {
    "hh": [["HH1", "HH2"]],
    "hl": [["HH1", "HH2", "HL1"]],
    "wm": [["HH1", "HH2", "LN"], ["HH1", "HH2", "WM3"]],
    "mn": [["HH1", "HH2", "LN"], ["HH1", "HH2", "MWM3"]],
    "ch": [["HH1", "HH2", "LN"], ["HH1", "HH2", "UF3"]],
    "fs": [["HH1", "HH2", "LN"], ["HH1", "HH2", "FS3"]],
    "bh": [["HH1", "HH2", "LN", "BHLN"], ["HH1", "HH2", "LN", "BH0"]],
    "fg": [["HH1", "HH2", "LN"], ["HH1", "HH2", "LN", "FGLN"], ["HH1", "HH2", "LN", "FG24"]],
}

frows, vrows, keys = [], [], {}
for path in sorted(glob.glob(os.path.join(sav_dir, "*.sav"))):
    name = os.path.splitext(os.path.basename(path))[0]
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    df, meta = pyreadstat.read_sav(path, apply_value_formats=False, user_missing=True)
    mf = mfiles.get(name, {})
    meta_names = {k[1] for k in mvars if k[0] == name}
    file_names = set(df.columns)
    dup_rows = int(df.duplicated().sum())
    frows.append({
        "file": name, "bytes": os.path.getsize(path), "sha256": sha,
        "rows": len(df), "variables": df.shape[1],
        "meta_case_count": mf.get("case_count"), "meta_var_count": mf.get("var_count"),
        "rows_match": str(len(df)) == str(mf.get("case_count")),
        "vars_match": str(df.shape[1]) == str(mf.get("var_count")),
        "vars_not_in_metadata": ";".join(sorted(file_names - meta_names)),
        "metadata_vars_not_in_file": ";".join(sorted(meta_names - file_names)),
        "duplicate_full_rows": dup_rows,
        "file_label": meta.file_label, "encoding": meta.file_encoding,
        "n_vars_with_user_missing": len(meta.missing_ranges or {}),
        "notes": meta.notes if hasattr(meta, "notes") else None,
    })
    keys[name] = {}
    for k in KEYS.get(name, []):
        if all(c in df.columns for c in k):
            sub = df[k]
            keys[name]["+".join(k)] = {
                "duplicated_rows": int(sub.duplicated(keep=False).sum()),
                "rows_with_missing_key": int(sub.isna().any(axis=1).sum())}
        else:
            keys[name]["+".join(k)] = {"missing_columns": [c for c in k if c not in df.columns]}
    for col in df.columns:
        s = df[col]
        vtype = meta.readstat_variable_types.get(col)
        um = (meta.missing_ranges or {}).get(col)
        um_txt = ";".join(f"{r['lo']}-{r['hi']}" if r["lo"] != r["hi"] else f"{r['lo']}" for r in um) if um else ""
        n_user = 0
        if um and vtype != "string":
            mask = pd.Series(False, index=s.index)
            for r in um:
                mask |= (s >= r["lo"]) & (s <= r["hi"])
            n_user = int(mask.sum())
        if vtype == "string":
            n_sys = int((s.isna() | (s.astype(str).str.strip() == "")).sum())
        else:
            n_sys = int(s.isna().sum())
        vl = meta.variable_value_labels.get(col, {})
        mv = mvars.get((name, col), {})
        valid_file = len(df) - n_sys - n_user
        vrows.append({
            "file": name, "variable": col, "label": meta.column_names_to_labels.get(col),
            "type": vtype, "spss_format": meta.original_variable_types.get(col),
            "measure": (meta.variable_measure or {}).get(col),
            "n_value_labels": len(vl),
            "value_labels": "; ".join(f"{k}={v}" for k, v in list(vl.items())[:60]),
            "user_missing_spec": um_txt, "n_user_missing": n_user,
            "n_system_missing_or_blank": n_sys, "n_valid": valid_file,
            "in_metadata": (name, col) in mvars,
            "meta_label": mv.get("label"), "meta_valid": mv.get("valid"), "meta_invalid": mv.get("invalid"),
            "valid_matches_metadata": (str(valid_file) == str(mv.get("valid"))) if mv else None,
            "label_matches_metadata": (meta.column_names_to_labels.get(col) or "").strip() == (mv.get("label") or "").strip() if mv else None,
        })
    print(f"{name}: {len(df):,} rows x {df.shape[1]} vars; dup rows {dup_rows}; keys {keys[name]}")

pd.DataFrame(frows).to_csv(os.path.join(outdir, "structural_files.csv"), index=False)
pd.DataFrame(vrows).to_csv(os.path.join(outdir, "structural_variables.csv"), index=False)
json.dump(keys, open(os.path.join(outdir, "structural_keys.json"), "w"), indent=1)
