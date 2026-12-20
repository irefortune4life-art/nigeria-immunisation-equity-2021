"""Phase 7 Stage 4: copy the validated Page 1 staging folder into the Power BI project.
Refuses to run while Power BI Desktop is open (it would overwrite the files on save). Backs up the whole report
definition first, replaces ONLY the Page 1 folder, and verifies that every other page file is byte-identical afterwards.
Usage: python -I 24c_phase7_apply_page1.py <project_dir>
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime

proj = sys.argv[1]
P7 = os.path.join(proj, "outputs", "phase7", "powerbi")
DEF = os.path.join(P7, "pbip", "NigeriaImmunisationEquity.Report", "definition")
PAGE = "ReportSection9eb8cf893720512b8f86"
STAGE = os.path.join(P7, "stage4_page1_staging", PAGE)

tl = subprocess.run(["tasklist", "/FI", "IMAGENAME eq PBIDesktop.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
if "PBIDesktop.exe" in tl:
    sys.exit("Power BI Desktop is still open. Close it (no need to save), then run this again.")


def tree_hashes(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root).replace("\\", "/")] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return out


before = tree_hashes(DEF)
stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup = os.path.join(P7, "backups", f"report_definition_before_page1_{stamp}")
shutil.copytree(DEF, backup)
assert tree_hashes(backup) == before, "backup verification failed"
target = os.path.join(DEF, "pages", PAGE)
shutil.rmtree(target)
shutil.copytree(STAGE, target)
after = tree_hashes(DEF)
others_before = {k: v for k, v in before.items() if not k.startswith(f"pages/{PAGE}/")}
others_after = {k: v for k, v in after.items() if not k.startswith(f"pages/{PAGE}/")}
result = {"backup": os.path.relpath(backup, proj).replace("\\", "/"), "files_backed_up": len(before),
          "other_files_identical": others_before == others_after, "other_files_checked": len(others_after),
          "page1_files_now": sorted(k for k in after if k.startswith(f"pages/{PAGE}/"))}
json.dump(result, open(os.path.join(P7, "p7_stage4_page1_apply_log.json"), "w"), indent=2)
print(json.dumps(result, indent=1))
if not result["other_files_identical"]:
    sys.exit("Other report files changed unexpectedly - restore from the backup.")
