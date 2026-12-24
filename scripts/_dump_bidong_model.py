import json
p = r"D:\Users\32088\桌面\mc\work_gameplay\resourcepack\Douluo_Gameplay\assets\douluo\models\item\npc_bi_dong.json"
j = json.load(open(p, encoding="utf-8"))
print("keys", list(j.keys()))
print("textures", j.get("textures"))
print("display", j.get("display"))
els = j["elements"]
for i,e in enumerate(els):
    a=e["from"]; b=e["to"]
    print(i, "from",[round(x,1) for x in a], "to",[round(x,1) for x in b], "rot", e.get("rotation"), "faces", list(e.get("faces",{}).keys()))
