"""Step 4 - build the shipmap-style basemap (bathymetry, lakes, rivers, borders) -> data/basemap.json.

Downloads Natural Earth GeoJSON layers (public domain), clips them to the NE Pacific and simplifies them.
Requires shapely.
"""
import json
import os

from shapely.geometry import box, shape
from shapely.ops import unary_union

from config import DATA, RAW, download

NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
BB = box(-180, 20, -90, 68)


def layer(name):
    return json.load(open(download(NE + name + ".geojson", os.path.join(RAW, "naturalearth", name + ".geojson"))))


def rings(geom, tol):
    g = geom.intersection(BB).simplify(tol, preserve_topology=True)
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    out = []
    for p in polys:
        if p.area < tol * tol * 4:
            continue
        for r in [p.exterior, *p.interiors]:
            c = [[round(x, 2), round(y, 2)] for x, y in r.coords]
            if len(c) > 3:
                out.append(c)
    return out


def lines(name, tol):
    res = []
    for ft in layer(name)["features"]:
        g = shape(ft["geometry"]).intersection(BB).simplify(tol)
        ls = [g] if g.geom_type == "LineString" else [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]
        res += [[[round(x, 2), round(y, 2)] for x, y in s.coords] for s in ls if len(s.coords) > 1]
    return res


out = {"bathy": []}
# each Natural Earth bathymetry layer is the area deeper than that depth
for depth, code in [(200, "K_200"), (1000, "J_1000"), (2000, "I_2000"), (3000, "H_3000"), (4000, "G_4000"), (5000, "F_5000")]:
    g = unary_union([shape(f["geometry"]).buffer(0) for f in layer(f"ne_10m_bathymetry_{code}")["features"]])
    out["bathy"].append({"d": depth, "rings": rings(g, 0.04)})
out["lakes"] = [r for f in layer("ne_50m_lakes")["features"] for r in rings(shape(f["geometry"]).buffer(0), 0.03)]
out["rivers"] = lines("ne_50m_rivers_lake_centerlines", 0.03)
out["states"] = lines("ne_50m_admin_1_states_provinces_lines", 0.03)
out["borders"] = lines("ne_50m_admin_0_boundary_lines_land", 0.03)

os.makedirs(DATA, exist_ok=True)
json.dump(out, open(os.path.join(DATA, "basemap.json"), "w"), separators=(",", ":"))
print("basemap written")
