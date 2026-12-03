"""Step 2 (optional) - find US core Argo floats whose path in YEAR overlaps the seal's track.

Ranks US (AOML) floats by closest approach to the seal, then by the closest profile pair within
150 km and 5 days, and reports each float's launch date and sensors (core = PRES/TEMP/PSAL only).
Run fetch_argo.py first so the GDAC index is cached.
"""
import gzip
import os

import netCDF4
import numpy as np
import pandas as pd

from config import GDAC, RAW, SEAL_TAG, YEAR, download, meop_file


def hav(la1, lo1, la2, lo2):
    r = np.pi / 180
    x = np.sin((la2 - la1) * r / 2) ** 2 + np.cos(la1 * r) * np.cos(la2 * r) * np.sin((lo2 - lo1) * r / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(x))


def chars(v):
    x = np.ma.filled(v[:], b" ")
    return b"".join(np.ravel(x)).decode(errors="ignore").strip()


# seal profiles in YEAR
d = netCDF4.Dataset(meop_file(SEAL_TAG))
st = pd.to_datetime("1950-01-01") + pd.to_timedelta(np.ma.filled(d["JULD"][:].astype(float), np.nan), unit="D")
sla = np.ma.filled(d["LATITUDE"][:].astype(float), np.nan)
slo = np.ma.filled(d["LONGITUDE"][:].astype(float), np.nan)
m = (st.year == YEAR) & np.isfinite(sla)
st, sla, slo = st[m], sla[m], slo[m]
box = (sla.min() - 3, sla.max() + 3, slo.min() - 6, slo.max() + 6)

# US float profiles near the seal track
rows = []
with gzip.open(os.path.join(RAW, "argo", "ar_index_global_prof.txt.gz"), "rt") as f:
    for line in f:
        if not line.startswith("aoml/"):
            continue
        p = line.split(",")
        if p[1][:4] != str(YEAR) or not p[2]:
            continue
        la, lo = float(p[2]), float(p[3])
        lo = lo - 360 if lo > 180 else lo
        if box[0] <= la <= box[1] and box[2] <= lo <= box[3]:
            rows.append((p[0].split("/")[1], pd.to_datetime(p[1], format="%Y%m%d%H%M%S"), la, lo))
a = pd.DataFrame(rows, columns=["wmo", "t", "lat", "lon"])

out = []
for w, g in a.groupby("wmo"):
    D = hav(g.lat.values[:, None], g.lon.values[:, None], sla[None, :], slo[None, :])
    dt = np.abs((g.t.values[:, None] - st.values[None, :]) / np.timedelta64(1, "D"))
    ok = (D < 150) & (dt < 5)
    best = (np.nan, np.nan)
    if ok.any():
        i, j = np.unravel_index(np.where(ok, D, np.inf).argmin(), D.shape)
        best = (round(D[i, j]), round(dt[i, j], 2))
    out.append((w, len(g), round(D.min()), *best))
res = pd.DataFrame(out, columns=["wmo", "n_prof", "min_dist_km", "pair_km", "pair_days"]).sort_values("min_dist_km").head(12)

info = []
for w in res.wmo:
    mp = download(f"{GDAC}/dac/aoml/{w}/{w}_meta.nc", os.path.join(RAW, "argo", "meta", f"{w}_meta.nc"))
    md = netCDF4.Dataset(mp)
    params = sorted({chars(r) for r in md["PARAMETER"][:]} - {""})
    info.append((chars(md["LAUNCH_DATE"])[:8], "core" if set(params) <= {"PRES", "TEMP", "PSAL"} else "BGC/other"))
res["launch"], res["type"] = zip(*info)
print(res.to_string(index=False))
