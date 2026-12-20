"""Issue #17 investigation (read-only): planned NICS/MICS clusters (report Table SD.2), final effective clusters (Table SD.3)
and clusters present in the household file (Phase 5 output, = DimDomain). Aggregate counts only.
Usage: python -I 30a_issue17_nics_cluster_reconciliation.py <project_dir> <out_csv>"""
import re
import sys

import pandas as pd

proj, out = sys.argv[1:3]
txt = open(f"{proj}/outputs/report_text.txt", encoding="utf-8").read().splitlines()
names = ["Abia", "Adamawa", "Akwa Ibom", "Anambra", "Bauchi", "Bayelsa", "Benue", "Borno", "Cross River", "Delta", "Ebonyi", "Edo", "Ekiti", "Enugu",
         "Gombe", "Imo", "Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Kogi", "Kwara", "Lagos", "Nasarawa", "Niger", "Ogun", "Ondo", "Osun", "Oyo",
         "Plateau", "Rivers", "Sokoto", "Taraba", "Yobe", "Zamfara", "FCT"]
i2 = max(i for i, l in enumerate(txt) if l.startswith("Table SD.2: Allocation of sample clusters"))   # the table itself, not the contents entry
i3 = next(i for i, l in enumerate(txt) if l.startswith("Table SD.3: Distribution of final effective sample") and i > i2)
sd2, sd3 = {}, {}
for l in txt[i2:i3]:
    m = re.match(r"^\s*(\d{1,2})\s+(.+?)\s+(\d+)\s+(?:(\d+)\s+)?(\d+)\s+20\s", l)   # NICS column is optional (blank for 17 states)
    if m:
        nm = next((n for n in names if m.group(2).strip().startswith(n.split()[0])), None)
        if nm and nm not in sd2:
            sd2[nm] = {"SD2_MICS_planned": int(m.group(3)), "SD2_NICS_planned": int(m.group(4) or 0), "SD2_total_planned": int(m.group(5))}
for l in txt[i3:i3 + 60]:
    m = re.match(r"^\s*([A-Za-z ]+?)\s+(\d+)\s+(\d+)\s+(\d+)\s+[\d,]+\s", l)
    if m:
        nm = next((n for n in names if m.group(1).strip().startswith(n)), None)
        if nm and nm not in sd3:
            sd3[nm] = {"SD3_final_total": int(m.group(2))}
G = pd.read_csv(f"{proj}/outputs/phase5/geo_state_sample_sizes.csv")
G["name"] = G.state.str.title().str.replace("Fct", "FCT")
rows = []
for n in names:
    g = G[G.name == n].iloc[0]
    rows.append({"state": n, **sd2.get(n, {}), **sd3.get(n, {}), "data_MICS": int(g.clusters_MICS), "data_NICS": int(g.clusters_NICS)})
T = pd.DataFrame(rows)
T["data_total"] = T.data_MICS + T.data_NICS
T["MICS_not_in_data"] = T.SD2_MICS_planned - T.data_MICS
T["NICS_not_in_data"] = T.SD2_NICS_planned - T.data_NICS
T["data_equals_SD3"] = T.data_total == T.SD3_final_total
assert (T.SD2_MICS_planned + T.SD2_NICS_planned == T.SD2_total_planned).all(), "SD.2 parse check: MICS + NICS must equal printed total in every state"
T.to_csv(out, index=False)
print("parsed SD.2 states:", len(sd2), "| SD.3 states:", len(sd3))
print("planned MICS", int(T.SD2_MICS_planned.sum()), "| planned NICS", int(T.SD2_NICS_planned.sum()), "| planned total", int(T.SD2_total_planned.sum()))
print("SD.3 final total", int(T.SD3_final_total.sum()), "| data total", int(T.data_total.sum()), "| data = SD.3 in", int(T.data_equals_SD3.sum()), "of 37 states")
print("MICS clusters planned but not in data:", int(T.MICS_not_in_data.sum()), "| NICS planned but not in data:", int(T.NICS_not_in_data.sum()))
print("states with NICS planned:", int((T.SD2_NICS_planned > 0).sum()), "| states with NICS in data:", int((T.data_NICS > 0).sum()))
print(T[T.NICS_not_in_data != 0][["state", "SD2_NICS_planned", "data_NICS", "NICS_not_in_data"]].to_string(index=False))
print("any state with more clusters in data than planned:", T[(T.MICS_not_in_data < 0) | (T.NICS_not_in_data < 0)].state.tolist())
