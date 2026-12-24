import json, os
root = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\douluo\models\item"
for n in ["bfx_bd_beam","bfx_bd_pillar","bfx_bd_wave","bfx_bd_spike","bfx_bd_slash","bfx_bd_special","bfx_bd_circle","bfx_angel_sword","bfx_angel_feather"]:
    j = json.load(open(os.path.join(root, n+".json"), encoding="utf-8"))
    els = j.get("elements", [])
    mn = [999,999,999]; mx=[-999,-999,-999]
    for e in els:
        a=e["from"]; b=e["to"]
        for i in range(3):
            mn[i]=min(mn[i],a[i],b[i]); mx[i]=max(mx[i],a[i],b[i])
    print(n, "els=",len(els), "min=",mn, "max=",mx, "parent=", j.get("parent"), "tex=", list(j.get("textures",{}).values())[:2])
