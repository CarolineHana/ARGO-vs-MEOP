"""Step 3 - grid the Argo float and elephant-seal profiles for the web page -> data/viz_data.json.

Uses adjusted values only: Argo QC flags 1-2, MEOP QC flags 1 or 8 (as in the MEOP tools).
Each profile is interpolated to a 10 dbar grid (0-2000 dbar) for the section plots; the raw
levels are kept for the animated profile and T-S diagram. Also stores a coastline (Natural Earth
50m via world-atlas) used by the map.
"""
import glob
import json
import os

import netCDF4
import numpy as np
import pandas as pd

from config import (ARGO_MATCH_CYCLE, ARGO_WMO, DATA, RAW, SEAL_MATCH_INDEX, SEAL_TAG, YEAR,
                    download, meop_file)

G = np.arange(0, 2001, 10.0)


def qc(d, name, flags):
    X = np.ma.filled(d[name][:].astype(float), np.nan)
    q = np.ma.filled(d[name + "_QC"][:], b" ")
    q = np.vectorize(lambda c: c.decode() if isinstance(c, bytes) else str(c))(q)
    return np.where(np.isin(q, flags), X, np.nan)


def to_list(a):
    return [None if np.isnan(v) else round(float(v), 3) for v in a]


def grid(P, X):
    ok = np.isfinite(P) & np.isfinite(X)
    if ok.sum() < 2:
        return [None] * len(G)
    p, x = P[ok], X[ok]
    o = np.argsort(p)
    p, i = np.unique(p[o], return_index=True)
    x = x[o][i]
    out = np.interp(G, p, x, left=np.nan, right=np.nan)
    out[(G < p.min()) & (G >= p.min() - 12)] = x[0]   # extend to the surface within 12 dbar
    return to_list(out)


def mld(Tg):
    """Mixed-layer depth: first level where T differs from T(10 dbar) by more than 0.2 degC."""
    T = np.array([np.nan if v is None else v for v in Tg])
    if np.isnan(T[1]):
        return None
    i = np.where(np.abs(T[1:] - T[1]) > 0.2)[0]
    return float(G[1 + i[0]]) if len(i) else None


def raw(P, T, S):
    ok = np.isfinite(P) & (np.isfinite(T) | np.isfinite(S))
    return dict(P=to_list(P[ok]), T=to_list(T[ok]), S=to_list(S[ok]))


def entry(t, lat, lon, P, T, S, match):
    Tg, Sg = grid(P, T), grid(P, S)
    return dict(t=t.strftime("%Y-%m-%dT%H:%M"), lat=round(float(lat), 3), lon=round(float(lon), 3),
                T=Tg, S=Sg, mld=mld(Tg), maxP=float(np.nanmax(P)) if np.isfinite(P).any() else 0.0,
                raw=raw(P, T, S), match=bool(match))


out = {"grid": G.tolist(), "year": YEAR}

# ---- Argo float
argo = []
for f in sorted(glob.glob(os.path.join(RAW, "argo", ARGO_WMO, "*_[0-9][0-9][0-9].nc"))):
    d = netCDF4.Dataset(f)
    P, T, S = (qc(d, v, ["1", "2"])[0] for v in ("PRES_ADJUSTED", "TEMP_ADJUSTED", "PSAL_ADJUSTED"))
    t = pd.to_datetime("1950-01-01") + pd.to_timedelta(float(d["JULD"][0]), unit="D")
    if t.year != YEAR:
        continue
    lon = float(d["LONGITUDE"][0])
    lon = lon - 360 if lon > 180 else lon
    cyc = int(d["CYCLE_NUMBER"][0])
    argo.append(dict(cyc=cyc, **entry(t, d["LATITUDE"][0], lon, P, T, S, cyc == ARGO_MATCH_CYCLE)))
out["argo"] = dict(id=ARGO_WMO, prof=argo)

# ---- elephant seal
d = netCDF4.Dataset(meop_file(SEAL_TAG))
t = pd.to_datetime("1950-01-01") + pd.to_timedelta(np.ma.filled(d["JULD"][:].astype(float), np.nan), unit="D")
la = np.ma.filled(d["LATITUDE"][:].astype(float), np.nan)
lo = np.ma.filled(d["LONGITUDE"][:].astype(float), np.nan)
P = np.ma.filled(d["PRES_ADJUSTED"][:].astype(float), np.nan)
T, S = qc(d, "TEMP_ADJUSTED", ["1", "8"]), qc(d, "PSAL_ADJUSTED", ["1", "8"])
idx = np.where((t.year == YEAR) & np.isfinite(la) & (np.isfinite(T) | np.isfinite(S)).any(1))[0]  # skip profiles with no good data
idx = idx[np.argsort(t[idx])]
out["seal"] = dict(id=SEAL_TAG, prof=[dict(i=int(i), **entry(t[i], la[i], lo[i], P[i], T[i], S[i], i == SEAL_MATCH_INDEX)) for i in idx])

# ---- coastline (world-atlas TopoJSON of Natural Earth 50m land)
tj = json.load(open(download("https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/land-50m.json", os.path.join(RAW, "land-50m.json"))))
sc, tl = tj["transform"]["scale"], tj["transform"]["translate"]
arcs = []
for arc in tj["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in arc:
        x += dx
        y += dy
        pts.append([x * sc[0] + tl[0], y * sc[1] + tl[1]])
    arcs.append(pts)


def ring(ids):
    r = []
    for k in ids:
        p = arcs[k] if k >= 0 else arcs[~k][::-1]
        r += p if not r else p[1:]
    return r


land = []
for g in tj["objects"]["land"]["geometries"]:
    for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
        for rr in poly:
            R = ring(rr)
            if any(-185 <= x <= -105 and 25 <= y <= 66 for x, y in R):
                land.append([[round(x, 2), round(y, 2)] for x, y in R])
out["land"] = land

os.makedirs(DATA, exist_ok=True)
json.dump(out, open(os.path.join(DATA, "viz_data.json"), "w"), separators=(",", ":"))
a = next(p for p in argo if p["match"])
s = next(p for p in out["seal"]["prof"] if p["match"])
print(f"argo: {len(argo)} profiles, match {a['t']}; seal: {len(out['seal']['prof'])} profiles, match {s['t']}")
