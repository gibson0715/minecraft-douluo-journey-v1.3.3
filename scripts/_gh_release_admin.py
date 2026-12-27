# -*- coding: utf-8 -*-
"""V1.4.1 Release 管理：删除旧附件、更新正文（token 只从环境变量 GH_TOKEN 读取）。"""
import json, os, sys, urllib.request

OWNER, REPO, RID = "gibson0715", "minecraft-douluo-journey-v1.3.3", 498780487
TOKEN = os.environ["GH_TOKEN"]
API = f"https://api.github.com/repos/{OWNER}/{REPO}/releases/{RID}"


def req(method, url, data=None, ctype="application/json"):
    r = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
        "Content-Type": ctype, "User-Agent": "douluo-release-admin"})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "list"
    st, body = req("GET", API)
    rel = json.loads(body)
    assets = rel.get("assets", [])
    if mode == "list":
        print("tag", rel.get("tag_name"), "name", rel.get("name"))
        for a in assets:
            print(" asset", a["id"], a["name"], a["size"])
        return
    if mode == "cleanup":
        for a in assets:
            if a["name"] not in ("douluo-journey-1.4.1.mrpack", "douluo-journey-1.4.1-PCL.zip"):
                s, _ = req("DELETE", f"https://api.github.com/repos/{OWNER}/{REPO}/releases/assets/{a['id']}")
                print("deleted", a["name"], s)
        return
    if mode == "rename":
        st, out = req("PATCH", API, json.dumps({"name": sys.argv[2]}).encode("utf-8"))
        print("renamed", st)
        return
    if mode == "body":
        body_md = open(sys.argv[2], encoding="utf-8").read()
        st, out = req("PATCH", API, json.dumps({"body": body_md}).encode("utf-8"))
        print("body updated", st)
        # 同步主分支上 tag v1.4.0 指向? 保持 tag 不变；仅更新正文与附件
        return


if __name__ == "__main__":
    main()