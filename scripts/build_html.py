"""Step 5 - inline the processed data into web/template.html -> index.html (a single self-contained page).

Notebook summaries (data/summary_all.json, data/summary_<year>.json, written by the export cell at the end
of each notebook in analysis/) are inlined when present and add the multi-year (2004–2015) and year scopes to the page.
Without them the page builds as before, with only the "One pair" scope.
"""
import glob
import json
import os

from config import DATA, ROOT

d = json.load(open(os.path.join(DATA, "viz_data.json")))
d["base"] = json.load(open(os.path.join(DATA, "basemap.json")))

scopes = []
for p in glob.glob(os.path.join(DATA, "summary_*.json")):
    s = json.load(open(p))
    if s.get("schema") != 1:
        print(f"skipped {os.path.basename(p)}: unknown schema {s.get('schema')!r}")
        continue
    scopes.append(s)
scopes.sort(key=lambda s: (s["scope"] != "all", [-ord(c) for c in s["scope"]]))   # "all" first, then newest year
d["scopes"] = scopes

html = open(os.path.join(ROOT, "web", "template.html")).read().replace("__DATA__", json.dumps(d, separators=(",", ":")))
with open(os.path.join(ROOT, "index.html"), "w") as f:
    f.write(html)
print(f"index.html written ({len(html) // 1024} KB); scopes: {', '.join(s['scope'] for s in scopes) or 'one pair only'}")
