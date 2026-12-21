"""Append one line to docs/activity.json (live work log shown on GitHub Pages).

Usage: python tools/post_activity.py "đang tối ưu engine Workbench"
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "thaomy2506tt-code/town-blender-cloud")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
if len(sys.argv) < 2:
    sys.exit("give a message")
msg = " ".join(sys.argv[1:])
path = "docs/activity.json"
api = f"https://api.github.com/repos/{REPO}/contents/{path}"
hdr = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json", "User-Agent": "live-log"}

import base64, subprocess
TOKEN = TOKEN or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
hdr["Authorization"] = f"Bearer {TOKEN}"

events = []
sha = None
try:
    req = urllib.request.Request(api, headers=hdr)
    r = json.load(urllib.request.urlopen(req, timeout=30))
    events = json.loads(base64.b64decode(r["content"]))
    sha = r["sha"]
except Exception:
    pass

events.append({"t": time.strftime("%H:%M:%S", time.gmtime()), "text": msg})
events = events[-12:]
payload = {"message": "Live activity: " + msg[:50] + " [skip ci]",
           "content": base64.b64encode(json.dumps(events, ensure_ascii=False).encode()).decode(), "branch": "main"}
if sha:
    payload["sha"] = sha
req = urllib.request.Request(api, data=json.dumps(payload).encode(), headers=hdr, method="PUT")
with urllib.request.urlopen(req, timeout=60) as r:
    print("logged", msg)
