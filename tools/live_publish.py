"""Publish live render progress to the docs/ folder on GitHub (pages source).

Used by the render workflow while Blender is drawing frames. Every call
updates docs/video/progress.json and optionally copies one frame to
docs/video/latest.png so the GitHub Pages viewer can show live progress.

Usage:
  python tools/live_publish.py --status rendering --frames 320 --clip demo
  python tools/live_publish.py --status rendering --frames 320 --clip demo --image bounce/clips/demo/segs/b00/0001.png
  python tools/live_publish.py --status done --frames 1800 --clip trong
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "thaomy2506tt-code/town-blender-cloud")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN is required")
API = f"https://api.github.com/repos/{REPO}/contents"
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")

ap = argparse.ArgumentParser()
ap.add_argument("--status", required=True)
ap.add_argument("--frames", type=int, default=0)
ap.add_argument("--clip", default="")
ap.add_argument("--image")
a = ap.parse_args()


def put(path, raw, message):
    b64 = base64.b64encode(raw).decode()
    for attempt in range(8):
        sha = None
        try:
            req = urllib.request.Request(f"{API}/{path}?ref={BRANCH}",
                                         headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "live-publish"})
            with urllib.request.urlopen(req, timeout=30) as r:
                sha = json.load(r).get("sha")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                print("read failed", e.code, flush=True)
        payload = {"message": message, "content": b64, "branch": BRANCH}
        if sha:
            payload["sha"] = sha
        req = urllib.request.Request(f"{API}/{path}", data=json.dumps(payload).encode(),
                                     headers={"Authorization": f"Bearer {TOKEN}",
                                              "Accept": "application/vnd.github+json",
                                              "User-Agent": "live-publish"}, method="PUT")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print(f"write failed {e.code}, retry {attempt + 1}", flush=True)
            time.sleep(2 + attempt * 3)
    raise SystemExit("could not publish progress")


progress = {"status": a.status, "frames": a.frames, "clip": a.clip, "updated": time.strftime("%H:%M:%S UTC", time.gmtime())}
put("docs/video/progress.json", json.dumps(progress).encode(), f"Live {a.status}: {a.frames} frames [skip ci]")
if a.image and os.path.exists(a.image):
    put("docs/video/latest.png", open(a.image, "rb").read(), "Live frame [skip ci]")

# Build a tiny animated GIF from the most recent rendered frames so the
# GitHub Pages viewer shows Blender drawing the scene, not just one still.
try:
    import glob
    from PIL import Image
    frames = sorted(glob.glob("bounce/clips/**/*.png", recursive=True), key=os.path.getmtime)[-10:]
    frames = [f for f in frames if os.path.getsize(f) > 2000]
    if len(frames) >= 3:
        ims = []
        for f in frames:
            im = Image.open(f).convert("RGB")
            im.thumbnail((270, 480))
            ims.append(im.copy())
        gif = "/tmp/live.gif"
        ims[0].save(gif, save_all=True, append_images=ims[1:], duration=220, loop=0, optimize=True)
        put("docs/video/live.gif", open(gif, "rb").read(), f"Live animation: {len(ims)} frames [skip ci]")
        print("published GIF with", len(ims), "frames", flush=True)
except Exception as e:
    print("GIF skipped:", type(e).__name__, e, flush=True)
print("published", progress, flush=True)
