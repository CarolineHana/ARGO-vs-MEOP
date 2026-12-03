"""Shared settings for the ARGO vs MEOP visualisation pipeline."""
import os
import ssl
import urllib.request

try:  # python.org builds on macOS ship without root certificates
    import certifi
    _CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    _CTX = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw")          # downloads (git-ignored)
DATA = os.path.join(ROOT, "data")        # processed data used by the web page
MEOP_DIR = os.environ.get("MEOP_DIR", os.path.join(RAW, "MEOP_USA"))  # unzipped MEOP-CTD USA folder

YEAR = 2022
GDAC = "https://data-argo.ifremer.fr"

# Platforms compared (chosen with find_overlap.py)
ARGO_WMO = "5906239"            # US core Argo float (AOML), APEX, deployed 2020-02-29
ARGO_DAC = "aoml"
ARGO_MATCH_CYCLE = 81           # 2022-05-09 profile closest to the seal
SEAL_TAG = "ct169-593-21"       # northern elephant seal, CTD-SRDL, MEOP-CTD USA (Feb-May 2022 trip)
SEAL_MATCH_INDEX = 290          # 2022-05-08 profile (75 km / 11 hours from the float profile)


def download(url, path):
    """Download url to path unless it already exists."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    print("downloading", url)
    req = urllib.request.Request(url, headers={"User-Agent": "argo-vs-meop-viz"})
    with urllib.request.urlopen(req, timeout=300, context=_CTX) as r, open(path, "wb") as f:
        f.write(r.read())
    return path


def meop_file(tag):
    """Path of a MEOP-CTD low-resolution profile file for a tag."""
    for sub in ("DATA", ""):
        p = os.path.join(MEOP_DIR, sub, f"{tag}_all_prof.nc")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"{tag}_all_prof.nc not found under {MEOP_DIR} (set MEOP_DIR)")
