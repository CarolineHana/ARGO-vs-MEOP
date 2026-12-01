"""Step 5 - inline the processed data into web/template.html -> index.html (a single self-contained page)."""
import json
import os

from config import DATA, ROOT

d = json.load(open(os.path.join(DATA, "viz_data.json")))
d["base"] = json.load(open(os.path.join(DATA, "basemap.json")))
html = open(os.path.join(ROOT, "web", "template.html")).read().replace("__DATA__", json.dumps(d, separators=(",", ":")))
with open(os.path.join(ROOT, "index.html"), "w") as f:
    f.write(html)
print(f"index.html written ({len(html) // 1024} KB)")
