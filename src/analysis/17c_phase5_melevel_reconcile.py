"""Phase 5 Part D: reconcile Phase 3's 334 melevel/welevel disagreements (HL14 link) with the UF4 link.
Aggregates only. Usage: python -I 17c_phase5_melevel_reconcile.py <sav_dir>"""
import os
import sys

import pyreadstat

s = sys.argv[1]
ch, _ = pyreadstat.read_sav(os.path.join(s, "ch.sav"), usecols=["HH1", "HH2", "LN", "UF4", "UF17", "melevel", "ED5A"])
hl, _ = pyreadstat.read_sav(os.path.join(s, "hl.sav"), usecols=["HH1", "HH2", "HL1", "HL14", "ED5A"])
wm, _ = pyreadstat.read_sav(os.path.join(s, "wm.sav"), usecols=["HH1", "HH2", "LN", "WM17", "welevel", "WB6A"])
c = ch.merge(hl[["HH1", "HH2", "HL1", "HL14"]].rename(columns={"HL1": "LN"}), on=["HH1", "HH2", "LN"], how="left")
b = c[c.HL14 > 0].merge(wm.rename(columns={"LN": "HL14"}), on=["HH1", "HH2", "HL14"], how="inner")
b = b[b.WM17 == 1]
d = b[b.melevel != b.welevel]
print("HL14 link, completed women:", len(b), "differ:", len(d))
print("  of which caretaker UF4 != natural mother HL14:", int((d.UF4 != d.HL14).sum()))
print("  of which UF4 == HL14 and roster ED5A != woman WB6A:", int(((d.UF4 == d.HL14) & (d.ED5A.fillna(-1) != d.WB6A.fillna(-1))).sum()))
print("  of which UF4 == HL14 and ED5A == WB6A:", int(((d.UF4 == d.HL14) & (d.ED5A.fillna(-1) == d.WB6A.fillna(-1))).sum()))
