"""Step 1 - download the Argo GDAC profile index and the chosen float's metadata and profiles for YEAR."""
import gzip
import os

from config import ARGO_DAC, ARGO_WMO, GDAC, RAW, YEAR, download

idx = download(f"{GDAC}/ar_index_global_prof.txt.gz", os.path.join(RAW, "argo", "ar_index_global_prof.txt.gz"))

prefix = f"{ARGO_DAC}/{ARGO_WMO}/profiles/"
files = []
with gzip.open(idx, "rt") as f:
    for line in f:
        if line.startswith(prefix) and line.split(",")[1][:4] == str(YEAR):
            files.append(line.split(",")[0])
print(f"{len(files)} profiles for float {ARGO_WMO} in {YEAR}")

out = os.path.join(RAW, "argo", ARGO_WMO)
download(f"{GDAC}/dac/{ARGO_DAC}/{ARGO_WMO}/{ARGO_WMO}_meta.nc", os.path.join(out, f"{ARGO_WMO}_meta.nc"))
for p in files:
    download(f"{GDAC}/dac/{p}", os.path.join(out, os.path.basename(p)))
