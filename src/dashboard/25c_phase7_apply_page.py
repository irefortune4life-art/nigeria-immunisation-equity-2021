"""Phase 7 Stage 4: copy ONE validated staged page folder into the Power BI project (generic; used from Page 2 on).
Refuses to run while Power BI Desktop is open. Backs up the whole report definition first, replaces only the named page
folder, and verifies that every other report file (including already-approved pages) is byte-identical afterwards.
Usage: python -I 25c_phase7_apply_page.py <project_dir> <page_id> <staging_dir> <label>
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime

proj, page, stage_dir, label = sys.argv[1:5]
P7 = os.path.join(proj, "outputs", "phase7", "powerbi")
DEF = os.path.join(P7, "pbip", "NigeriaImmunisationEquity.Report", "definition")
STAGE = os.path.join(stage_dir, page)
assert os.path.isdir(STAGE), STAGE
if "PBIDesktop.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq PBIDesktop.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout:
    sys.exit("Power BI Desktop is still open. Close it (no need to save), then run this again.")


def tree(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace("\\", "/")] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


before = tree(DEF)
backup = os.path.join(P7, "backups", f"report_definition_before_{label}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
shutil.copytree(DEF, backup)
assert tree(backup) == before, "backup verification failed"
target = os.path.join(DEF, "pages", page)
shutil.rmtree(target)
shutil.copytree(STAGE, target)
after = tree(DEF)
pre = f"pages/{page}/"
others_same = {k: v for k, v in before.items() if not k.startswith(pre)} == {k: v for k, v in after.items() if not k.startswith(pre)}
res = {"backup": os.path.relpath(backup, proj).replace("\\", "/"), "files_backed_up": len(before), "other_files_identical": others_same,
       "other_files_checked": len([k for k in after if not k.startswith(pre)]), "page_files_now": sorted(k for k in after if k.startswith(pre))}
json.dump(res, open(os.path.join(P7, f"p7_stage4_{label}_apply_log.json"), "w"), indent=2)
print(json.dumps(res, indent=1))
if not others_same:
    sys.exit("Other report files changed unexpectedly - restore from the backup.")
