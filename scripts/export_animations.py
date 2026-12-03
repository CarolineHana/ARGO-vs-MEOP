"""Step 6 (optional) - export the 'Float cycle' and 'Seal dives' animations as .mov files on black.

Opens the built index.html in headless Chrome (Playwright), enlarges one motion panel to fill a
1920x1080 frame, turns the backgrounds black, steps the cycle frame by frame and encodes the frames
with ffmpeg (H.264 in a QuickTime .mov). Output goes to exports/ (git-ignored).

Requires: pip install playwright (uses the installed Google Chrome) and ffmpeg on the PATH.
Usage: python export_animations.py [--fps 30] [--seconds 18] [--prores]
"""
import argparse
import os
import subprocess

from playwright.sync_api import sync_playwright

from config import ROOT

CSS = """
#intro,.top,.tool,.ptl,.rowhead,.help,.tip{display:none!important}
html,body,#app,.panel,.row,.grid,.cell{background:#000!important}
#p2.active{padding:28px 36px!important;height:100vh!important}
.row{border:none!important;padding:0!important}
.grid{grid-template-columns:1fr!important;gap:0!important}
.c1,.c2,.c3{position:fixed!important;left:-4000px;top:0;width:600px;height:400px}
.cell svg rect[fill="#152731"]{fill:#000!important}
"""

PANELS = [("rowArgo", "rowSeal", "float_cycle"), ("rowSeal", "rowArgo", "seal_dive_cycle")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--seconds", type=float, default=18.0, help="length of one cycle (the page plays it in 18 s)")
    ap.add_argument("--hold", type=float, default=1.5, help="seconds to hold the last frame")
    ap.add_argument("--prores", action="store_true", help="encode Apple ProRes 422 HQ instead of H.264")
    a = ap.parse_args()

    out_dir = os.path.join(ROOT, "exports")
    os.makedirs(out_dir, exist_ok=True)
    n = int(round(a.fps * a.seconds))
    hold = int(round(a.fps * a.hold))

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        for show, hide, name in PANELS:
            page = browser.new_page(viewport={"width": 960, "height": 540}, device_scale_factor=2)
            page.goto("file://" + os.path.join(ROOT, "index.html"))
            page.wait_for_timeout(800)
            page.add_style_tag(content=CSS + f"#{hide}{{display:none!important}}")
            page.evaluate("""() => {
                document.body.classList.remove('intro');
                document.querySelector('[data-tab=p2]').click();
            }""")
            page.wait_for_timeout(500)
            page.evaluate("() => { gStop(); rows.forEach(r => r.build()); }")
            page.wait_for_timeout(300)

            path = os.path.join(out_dir, f"{name}.mov")
            codec = (["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"] if a.prores else
                     ["-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-tag:v", "avc1"])
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps),
                                   "-i", "-", *codec, "-movflags", "+faststart", path], stdin=subprocess.PIPE)
            for i in range(n + 1):
                page.evaluate(f"() => setProg({i / n})")
                png = page.screenshot(type="png")
                ff.stdin.write(png)
                if i == n:
                    for _ in range(hold):
                        ff.stdin.write(png)
            ff.stdin.close()
            ff.wait()
            page.close()
            print("wrote", path)
        browser.close()


if __name__ == "__main__":
    main()
