import json
d = json.load(open(r"D:\Users\32088\桌面\mc\work_gameplay\external_review_20261224\动作与纯粒子_解压\04_纯粒子源码\moves.json", encoding="utf-8"))
print("top keys:", list(d.keys())[:20])
for k in list(d.keys())[:6]:
    v = d[k]
    print("KEY", k, type(v).__name__, (len(v) if hasattr(v, "__len__") else ""))
w = d["weapons"][4]
print("weapon keys:", list(w.keys()))
print("w4 id/name:", w.get("id"), w.get("name"), w.get("oldName"), w.get("animPrefix"))
s = w["skills"][1]
print("skill keys:", list(s.keys()))
for k, v in s.items():
    sv = json.dumps(v, ensure_ascii=False)
    print(" ", k, "=", sv[:320])
