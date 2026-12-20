"""Build DATASET_INVENTORY.xlsx and IMMUNISATION_VARIABLE_MAPPING.xlsx from
the verified profiles and the IHSN-derived dictionary. Reads only; writes new
files to the project root. No statistics are computed from microdata.

Usage: python -I 04_build_spreadsheets.py <project_root>
"""
import json
import os
import re
import sys

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

root = sys.argv[1]
J = lambda *p: os.path.join(root, *p)
dic = pd.read_csv(J("outputs", "mics_nga2021_dictionary_full.csv"))
who = json.load(open(J("outputs", "who_profile.json"), encoding="utf-8"))
sums = dict(l.split()[::-1] for l in open(J("outputs", "checksums_sha256.txt")))
sums = {k.lstrip("*"): v for k, v in sums.items()}
DL = "2026-12-14"

# ---------------------------------------------------------------- inventory
acq = [
    ("WHO-01", "WHO Immunization Data Portal", "data_raw/who/coverage-data.xlsx", "Vaccination coverage (ADMIN, OFFICIAL, WUENIC, HPV, PAB), all countries, 1980-2025",
     "https://srhdpeuwpubsa-geecgzbpd5h0fueu.z01.azurefd.net/whdh/WIISE/export/coverage-data.xlsx", "WUENIC 2025 revision (completed 15 Jul 2026); file stamp 'Created: 2026-14-12 11:01 UTC'", "Country-year-antigen"),
    ("WHO-02", "WHO Immunization Data Portal", "data_raw/who/wuenic-input-to-pdf.xlsx", "WUENIC country-profile inputs: estimate, grade of confidence, admin/official coverage, numerators, UNPD births & surviving infants",
     "https://immunizationdata.who.int/docs/librariesprovider21/additional-datasets/wuenic-input-to-pdf.xlsx?sfvrsn=518b1ab4_1", "WUENIC 2025 revision", "Country-year-vaccine"),
    ("WHO-03", "WHO Immunization Data Portal", "data_raw/who/coverage-survey-data.xlsx", "Survey coverage results used by WUENIC (incl. Nigeria MICS 2021, DHS 2024)",
     "https://immunizationdata.who.int/docs/librariesprovider21/additional-datasets/coverage-survey-data.xlsx?sfvrsn=cafe05bd_1", "ReadMe: last update 15 Jul 2026", "Survey-vaccine-evidence-age"),
    ("WHO-04", "WHO Immunization Data Portal", "data_raw/who/other-indicators-data.xlsx", "JRF programme indicators (dropout, district coverage bands, schedule, financing, surveillance)",
     "https://srhdpeuwpubsa-geecgzbpd5h0fueu.z01.azurefd.net/whdh/WIISE/export/other-indicators-data.xlsx", "Not stated in file beyond 'updated as received'", "Country-year-indicator"),
    ("WHO-05", "WHO Immunization Data Portal", "data_raw/who/vaccine-introduction-data.xlsx", "Vaccine introduction status by country-year",
     "https://srhdpeuwpubsa-geecgzbpd5h0fueu.z01.azurefd.net/whdh/WIISE/export/vaccine-introduction-data.xlsx", "Not stated", "Country-year-vaccine"),
    ("WHO-06", "WHO Immunization Data Portal", "data_raw/who/vaccine-schedule-data.xlsx", "Current national immunisation schedules (2025 only)",
     "https://srhdpeuwpubsa-geecgzbpd5h0fueu.z01.azurefd.net/whdh/WIISE/export/vaccine-schedule-data.xlsx", "Year column = 2025 only", "Country-vaccine-dose"),
    ("IHSN-01", "IHSN Central Data Catalog (World Bank DDI)", "docs_reference/IHSN_NGA_2021_MICS_metadata.json", "Nigeria MICS 2021 study + variable metadata (2,271 variables, 8 files, per-variable valid/invalid counts)",
     "https://datacatalog.ihsn.org/metadata/export/11598/json", "DDI version 01 (2023-07-27); catalog entry created 12 Oct 2023", "Variable"),
    ("IHSN-02", "IHSN Central Data Catalog (World Bank DDI)", "docs_reference/IHSN_NGA_2021_MICS_DDI_codebook.xml", "Same metadata as DDI 2.5 XML codebook",
     "https://datacatalog.ihsn.org/metadata/export/11598/ddi", "DDI version 01 (2023-07-27)", "Variable"),
    ("IHSN-03", "IHSN Central Data Catalog (World Bank DDI)", "docs_reference/IHSN_NGA_2021_MICS_documentation.pdf", "Catalog documentation PDF (1,066 pages; generated from DDI)",
     "https://datacatalog.ihsn.org/catalog/11598/pdf-documentation", "DDI version 01", "Document"),
]
rows = []
for i, src, path, desc, url, ver, unit in acq:
    rows.append({"ID": i, "Source": src, "Local path (project-relative)": path, "Description": desc, "Download URL": url,
                 "Version / publication": ver, "Unit of record": unit, "Downloaded (UTC date)": DL,
                 "Size (bytes)": os.path.getsize(J(path)), "SHA-256": sums.get(path, ""),
                 "Status": "Acquired and verified (HTTP 200, opened successfully)"})
inv = pd.DataFrame(rows)

missing = pd.DataFrame([
    {"ID": "MICS-01", "Item": "Nigeria MICS 2021 microdata (SPSS: hh, hl, wm, bh, fg, ch, fs, mn)", "Where": "https://mics.unicef.org/surveys (IHSN 'Get Microdata' redirects here)",
     "Outcome": "Not acquired. mics.unicef.org served a Cloudflare bot-check page (HTTP 403) to the automated browser; MICS microdata also require a free account and a short data request.",
     "Action needed from you": "Log in / register at mics.unicef.org, request the Nigeria 2021 datasets, download the SPSS zip, save unchanged to data_raw/mics/."},
    {"ID": "MICS-02", "Item": "Nigeria MICS 2021 Survey Findings Report (SFR) PDF", "Where": "https://mics-surveys-prod.s3.amazonaws.com/MICS6/West%20and%20Central%20Africa/Nigeria/2021/Survey%20findings/Nigeria%202021_MICS_SFR_English.pdf",
     "Outcome": "Link published on IHSN returned HTTP 403 AccessDenied (S3).", "Action needed from you": "Download the report from the Nigeria survey page on mics.unicef.org (or NBS website) into docs_reference/."},
    {"ID": "MICS-03", "Item": "Nigeria MICS 2021 Statistical Snapshots PDF", "Where": "https://mics-surveys-prod.s3.amazonaws.com/MICS6/West%20and%20Central%20Africa/Nigeria/2021/Snapshots/Nigeria%20MICS%202021%20Statistical%20Snapshots_English.pdf",
     "Outcome": "HTTP 403 AccessDenied (S3).", "Action needed from you": "As MICS-02."},
    {"ID": "MICS-04", "Item": "MICS6 questionnaires and tabulation plan / syntax", "Where": "https://mics.unicef.org/tools?round=mics6",
     "Outcome": "Not attempted after the Cloudflare check on the same domain.", "Action needed from you": "Download the Nigeria-specific Under-five questionnaire and the MICS6 tabulation plan (immunisation tables) into docs_reference/."},
    {"ID": "UNICEF-01", "Item": "wuenic2025rev_web-update.xlsx; survey-data_wuenic2025rev.xlsx; wuenic_input_to_pdf.xlsx", "Where": "https://data.unicef.org/resources/dataset/immunization/",
     "Outcome": "Links found (page lists them dated 14-15 Jul 2026), but direct download returned HTTP 403 to a non-browser client. Not worked around. WHO-01..03 carry the same WUENIC 2025 revision.",
     "Action needed from you": "Optional: download manually in a browser into data_raw/unicef/ for cross-check against WHO-01..03."},
])

sheet_rows = []
for f, v in who.items():
    for s, q in v["sheets"].items():
        sheet_rows.append({"File": f, "Sheet": s, "Rows": q["rows"], "Columns": q["cols"], "Exact duplicate rows": q["duplicate_rows"],
                           "Cells missing (total)": sum(q["missing"].values()), "Column names": ", ".join(map(str, q["columns"].keys())),
                           "Note": "Header is on row 2 (row 1 is a title)" if f == "coverage-survey-data.xlsx" and s == "survey_output" else
                                   ("Includes 1 footer row ('Created: ...') counted in Rows" if s == "Data" and f == "coverage-data.xlsx" else "")})
sheets = pd.DataFrame(sheet_rows)

files_desc = {"hh": "Household", "hl": "Household members listing", "wm": "Women 15-49", "bh": "Birth history", "fg": "FGM (women 15-49)",
              "ch": "Children under 5 (incl. Immunization module)", "fs": "Children 5-17", "mn": "Men 15-49"}
mics_files = []
for fn, g in dic.groupby("file_name"):
    tot = (pd.to_numeric(g.valid_n_metadata, errors="coerce").fillna(0) + pd.to_numeric(g.invalid_n_metadata, errors="coerce").fillna(0))
    mics_files.append({"MICS file": fn, "Content": files_desc.get(fn, ""), "Variables (metadata)": len(g),
                       "Records (metadata: valid+invalid, identical across all variables)": int(tot.max()) if tot.min() == tot.max() else f"{int(tot.min())}-{int(tot.max())}",
                       "Status": "Metadata only - microdata NOT acquired"})
mics_files = pd.DataFrame(mics_files)

# who column dictionary
wcols = []
for f, v in who.items():
    for s, q in v["sheets"].items():
        if q["rows"] < 100:
            continue
        for c, t in q["columns"].items():
            wcols.append({"File": f, "Sheet": s, "Column": c, "pandas dtype": t, "Missing": q["missing"].get(c, 0),
                          "Missing %": round(100 * q["missing"].get(c, 0) / q["rows"], 2)})
wcols = pd.DataFrame(wcols)

out1 = J("DATASET_INVENTORY.xlsx")
with pd.ExcelWriter(out1, engine="openpyxl") as xw:
    pd.DataFrame({"Item": ["Project", "Prepared", "Scope", "Counts basis", "Not included"],
                  "Value": ["Nigeria Immunisation Equity Analytics", DL,
                            "Every file downloaded, every file attempted but not acquired, and a structural profile of each.",
                            "WHO counts were computed from the downloaded files. MICS counts are taken from IHSN/World Bank DDI metadata, NOT from microdata.",
                            "No coverage statistics have been calculated."]}).to_excel(xw, sheet_name="README", index=False)
    inv.to_excel(xw, sheet_name="Acquired_files", index=False)
    missing.to_excel(xw, sheet_name="Not_acquired", index=False)
    sheets.to_excel(xw, sheet_name="WHO_sheet_profile", index=False)
    wcols.to_excel(xw, sheet_name="WHO_column_dictionary", index=False)
    mics_files.to_excel(xw, sheet_name="MICS_file_structure", index=False)
    dic.to_excel(xw, sheet_name="MICS_full_dictionary", index=False)

# ---------------------------------------------------------------- mapping
im = dic[(dic.file_name == "ch") & dic.variable.str.match(r"^IM")].copy()
ANT = {"B": ("BCG", "BCG", "BCG"), "H0": ("HepB birth dose", "HEPB_BD", "HepBB"), "P0": ("OPV0 (birth)", "-", "-"),
       "P1": ("OPV1", "-", "-"), "P2": ("OPV2", "-", "-"), "P3": ("OPV3", "POL3", "Pol3"), "I": ("IPV", "IPV1", "IPV1"),
       "PENTA1": ("Penta1 (DTP-HepB-Hib 1)", "DTPCV1", "DTP1"), "PENTA2": ("Penta2", "-", "-"),
       "PENTA3": ("Penta3 (DTP-HepB-Hib 3)", "DTPCV3 / HEPB3 / HIB3", "DTP3 / HepB3 / Hib3"),
       "PCV1": ("PCV1", "PCV1", "-"), "PCV2": ("PCV2", "-", "-"), "PCV3": ("PCV3", "PCVC", "PCVC"),
       "N1": ("Measles 1", "MCV1", "MCV1"), "N2": ("Measles 2", "MCV2", "MCV2"), "MV": ("MenA conjugate", "MEN_A_CONJ", "MENGA"),
       "Y": ("Yellow fever", "YFV", "YFV"), "Z1": ("Vitamin A 1 (supplement, not a vaccine)", "VAD1 (not WUENIC)", "-"), "Z2": ("Vitamin A 2 (supplement)", "-", "-")}
RECALL = {"IM14": "BCG", "IM15": "HepB birth dose", "IM16": "OPV (any)", "IM17": "OPV0 (within 2 weeks)", "IM18": "OPV (number)",
          "IM19": "IPV (with last OPV)", "IM20": "Penta (any)", "IM21": "Penta (number)", "IM22": "PCV (any)", "IM23": "PCV (number)",
          "IM26": "Measles (any)", "IM26A": "Measles (number)", "IM27": "Yellow fever", "IM27A": "MenA conjugate", "IM27B": "Vitamin A"}


def classify(v):
    m = re.match(r"^IM6([A-Z0-9]+?)([DMY])$", v)
    if m and m.group(1) in ANT:
        a = ANT[m.group(1)]
        return ("Card/document: dose date", a[0], {"D": "day", "M": "month", "Y": "year"}[m.group(2)], a[1], a[2],
                "0=not given; 44/4444=marked on card (no date); 66/6666=mother reported; 99/9999=no response. Recode before any date arithmetic.")
    if v in RECALL:
        return ("Caregiver recall (no card / dose not on card)", RECALL[v], "", "", "", "1=yes 2=no 8=DK 9=NR; count items 8=DK 9=NR")
    if v in ("IM2", "IM3", "IM5"):
        return ("Card / document availability", "All", "", "", "", "Determines record vs recall evidence")
    if re.match(r"^IM(8|12)[A-E]$", v) or v == "IM9":
        return ("Campaign / SIA participation", "Campaign doses", "", "", "", "Campaign doses are not routine doses; keep separate")
    if v == "IM11":
        return ("Ever vaccinated (recall)", "Any", "", "", "", "Not a zero-dose definition on its own")
    if v.startswith("IM28"):
        return ("Place of vaccination (multi-select)", "", "", "", "", "")
    if v == "IM30":
        return ("Interviewer check: all recommended received", "", "", "", "", "Check item, not a derived indicator")
    if v.startswith("IM31"):
        return ("Reason not (fully) vaccinated (multi-select)", "", "", "", "", "Demand/supply barrier analysis")
    return ("Other", "", "", "", "", "")


cl = im.variable.apply(classify)
mp = pd.DataFrame({
    "MICS file": "ch", "Variable": im.variable, "Label": im.label,
    "Role": [c[0] for c in cl], "Antigen / item": [c[1] for c in cl], "Date part": [c[2] for c in cl],
    "WHO coverage-data ANTIGEN": [c[3] for c in cl], "WUENIC master Vaccine": [c[4] for c in cl],
    "Valid n (metadata)": im.valid_n_metadata, "Sysmiss n (metadata)": im.invalid_n_metadata,
    "Min": im.min_metadata, "Max": im.max_metadata, "Codes (metadata)": im.categories.fillna("").str.slice(0, 500),
    "Handling note": [c[5] for c in cl],
})

design = pd.DataFrame([
    ("HH1 / UF1", "Cluster number", "Cluster ID", "ch, hh, all", "Range 1-2187"),
    ("PSU", "Primary sampling unit", "Sampling cluster (use for SE)", "ch (not found in hh metadata)", "Range 1-2187"),
    ("stratum", "Stratum", "Sampling stratum (use for SE)", "ch", "Range 1-37. Same count as states: confirm in SFR Appendix A whether strata are state only or state x urban/rural."),
    ("chweight", "Children under 5's sample weight (MICS-NICS)", "Survey weight - combined MICS+NICS sample", "ch", "Valid for all 31,103; min 0.0"),
    ("chweightMICS", "Children under 5's sample weight (MICS)", "Survey weight - MICS sample only", "ch", "Missing for 4,177 records (likely NICS-only cases - UNVERIFIED)"),
    ("survey", "Case source", "Sample membership", "ch, hh, wm", "0=MICS, 1=NICS"),
    ("hhweight / hhweightMICS", "Household weights (MICS-NICS / MICS)", "Survey weight", "hh, hl", ""),
    ("wmweight", "Woman's sample weight (MICS)", "Survey weight", "wm, bh, fg", ""),
    ("UF17", "Result of interview (child)", "Eligibility filter", "ch", "1=Completed. Coverage analysis normally restricted to completed interviews."),
    ("UF7D/M/Y, CDOI", "Interview date", "Fieldwork timing", "ch", "Months 9-12, year 2021 only (metadata range)"),
], columns=["Variable", "Label", "Design role", "Files", "Note"])

geo = pd.DataFrame([
    ("HH7", "Region (actually the 36 states + FCT)", "State", 37, "1=ABIA ... 37=FCT; full list in MICS_full_dictionary"),
    ("zone", "Geopolitical zone", "Zone", 6, "North Central, North East, North West, South East, South South, South West"),
    ("HH6", "Area", "Residence", 2, "1=Urban, 2=Rural"),
    ("(none)", "LGA / ward / GPS", "Sub-state", 0, "No LGA or GPS variable in the public metadata - sub-state mapping not possible from this source"),
], columns=["Variable", "Label", "Level", "Categories", "Note"])

eq = pd.DataFrame([
    ("windex5", "Wealth index quintile (combined)", "Wealth", "0=None(?) code present - confirm meaning; 1-5 poorest-richest"),
    ("windex5MICS", "Wealth index quintile - MICS", "Wealth", "Missing 4,164 - MICS-only version"),
    ("windex5u / windex5r", "Urban / rural wealth quintiles", "Wealth", "Within-area quintiles"),
    ("melevel", "Mother's education", "Education", "0 None,1 Primary,2 JSS,3 SSS,4 Higher,9 Missing/DK"),
    ("ethnicity", "Ethnicity of household head", "Ethnicity", "9 groups + Other"),
    ("HL4", "Sex of child", "Sex", "1/2"),
    ("CAGE, CAGE_6", "Child age in months / 6 groups", "Age", "299 missing (no date of birth)"),
    ("cdisability", "Child functional difficulty (2-4 y)", "Disability", "Only age 2-4: limited overlap with 12-23 m cohort"),
    ("cinsurance", "Child health insurance", "Health system", "299 missing"),
], columns=["Variable", "Label", "Dimension", "Note"])

out2 = J("IMMUNISATION_VARIABLE_MAPPING.xlsx")
with pd.ExcelWriter(out2, engine="openpyxl") as xw:
    pd.DataFrame({"Item": ["Purpose", "Source", "Caveat"],
                  "Value": ["Map Nigeria MICS 2021 immunisation, design, geography and equity variables, and crosswalk MICS antigens to WHO/WUENIC codes.",
                            "IHSN DDI metadata for NGA_2021_MICS_v01_M (variable names, labels, codes, valid/sysmiss counts). WHO codes from downloaded WHO files.",
                            "Counts are metadata counts across ALL children 0-59 m, not the 12-23 m analytic cohort. Must be re-verified against microdata once acquired."]}).to_excel(xw, sheet_name="README", index=False)
    mp.to_excel(xw, sheet_name="MICS_immunisation_vars", index=False)
    design.to_excel(xw, sheet_name="Survey_design_vars", index=False)
    geo.to_excel(xw, sheet_name="Geography_vars", index=False)
    eq.to_excel(xw, sheet_name="Equity_stratifiers", index=False)

for p in (out1, out2):
    wb = load_workbook(p)
    for ws in wb.worksheets:
        ws.freeze_panes = "A2"
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        for col in ws.columns:
            w = max(len(str(c.value or "")) for c in list(col)[:200])
            ws.column_dimensions[col[0].column_letter].width = min(max(10, w + 2), 60)
        ws.auto_filter.ref = ws.dimensions
    wb.save(p)
print("ok", out1, out2, len(mp), "immunisation vars mapped")
