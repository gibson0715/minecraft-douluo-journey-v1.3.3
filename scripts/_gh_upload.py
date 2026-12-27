# -*- coding: utf-8 -*-
"""上传 Release 附件（流式，支持中文文件名与 GB 级文件）"""
import json
import os
import ssl
import sys
import http.client
import urllib.parse

OWNER = "gibson0715"
REPO = "minecraft-douluo-journey-v1.3.3"
RELEASE_ID = 498780487


def upload(path, name=None):
    token = os.environ["GH_TOKEN"]
    name = name or os.path.basename(path)
    size = os.path.getsize(path)
    q = urllib.parse.urlencode({"name": name})
    conn = http.client.HTTPSConnection("uploads.github.com", 443,
                                       context=ssl.create_default_context(), timeout=3600)
    conn.putrequest("POST", f"/repos/{OWNER}/{REPO}/releases/{RELEASE_ID}/assets?{q}")
    conn.putheader("Authorization", f"Bearer {token}")
    conn.putheader("Accept", "application/vnd.github+json")
    conn.putheader("Content-Type", "application/octet-stream")
    conn.putheader("Content-Length", str(size))
    conn.putheader("User-Agent", "douluo-release-uploader")
    conn.endheaders()
    sent = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            conn.send(chunk)
            sent += len(chunk)
            if sent % (64 * 1024 * 1024) < 4 * 1024 * 1024:
                print(f"  {sent/1048576:.0f}/{size/1048576:.0f} MB", flush=True)
    r = conn.getresponse()
    body = r.read().decode("utf-8", "replace")
    print("HTTP", r.status, flush=True)
    try:
        d = json.loads(body)
    except Exception:
        print(body[:500])
        return None
    if r.status in (200, 201):
        print("URL", d.get("browser_download_url"), flush=True)
        return d.get("browser_download_url")
    print("ERR", body[:400])
    return None


KINDS = {
    "mrpack": ("D:\\Users\\32088\\桌面\\mc\\渐渐的斗罗之旅V1.4.1.mrpack", "douluo-journey-1.4.1.mrpack"),
    "pcl": ("D:\\Users\\32088\\桌面\\mc\\渐渐的斗罗之旅V1.4.1-PCL.zip", "douluo-journey-1.4.1-PCL.zip"),
}


if __name__ == "__main__":
    kind = sys.argv[1]
    if kind in KINDS:
        path, name = KINDS[kind]
    else:
        path, name = kind, (sys.argv[2] if len(sys.argv) > 2 else os.path.basename(kind))
    upload(path, name)
