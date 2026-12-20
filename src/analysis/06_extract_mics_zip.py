"""Extract the nested MICS SPSS zip into a separate working folder.
The original zip in data_raw/mics/ is only read, never changed.
Refuses any archive member whose path would land outside the target folder.

Usage: python -I 06_extract_mics_zip.py <outer.zip> <target_dir>
"""
import hashlib
import io
import os
import sys
import zipfile

outer, target = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(target, exist_ok=True)
oz = zipfile.ZipFile(outer)
inner_name = [n for n in oz.namelist() if n.lower().endswith(".zip")][0]
iz = zipfile.ZipFile(io.BytesIO(oz.read(inner_name)))
for m in iz.infolist():
    dest = os.path.abspath(os.path.join(target, m.filename))
    if not dest.startswith(target + os.sep):
        sys.exit(f"unsafe path in archive: {m.filename}")
    if m.is_dir():
        continue
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    data = iz.read(m)
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"{hashlib.sha256(data).hexdigest()}  {os.path.relpath(dest, target)}  {len(data):,}")
