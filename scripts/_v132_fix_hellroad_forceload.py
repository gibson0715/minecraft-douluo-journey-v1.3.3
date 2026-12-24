# -*- coding: utf-8 -*-
from pathlib import Path
B = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay\shalu\hellroad")
add = ("# v132：地狱路三段桥面距离较远，出发时临时强加载三个关卡区块（仅 3 块），结束/失败时卸载\n"
       "execute in douluo:slaughter_city run forceload add 0 -430 0 -430\n"
       "execute in douluo:slaughter_city run forceload add 0 -730 0 -730\n"
       "execute in douluo:slaughter_city run forceload add 0 -1010 0 -1010\n")
rem = ("# v132：卸载地狱路三处临时强加载区块\n"
       "execute in douluo:slaughter_city run forceload remove 0 -430 0 -430\n"
       "execute in douluo:slaughter_city run forceload remove 0 -730 0 -730\n"
       "execute in douluo:slaughter_city run forceload remove 0 -1010 0 -1010\n")
p = B / "start.mcfunction"
s = p.read_text(encoding="utf-8")
if "forceload" not in s:
    lines = s.split("\n")
    # 在 spawn_stage1 之前加入强加载
    idx = next(i for i, l in enumerate(lines) if "spawn_stage1" in l)
    lines.insert(idx, add.rstrip("\n"))
    p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print("start patched")
for name in ["fail.mcfunction", "stage3_clear.mcfunction"]:
    p = B / name
    s = p.read_text(encoding="utf-8")
    if "forceload" not in s:
        s = s.rstrip("\n") + "\n" + rem
        p.write_text(s, encoding="utf-8", newline="\n")
        print(name, "patched")

# probe：里程碑重试读取
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py")
s = p.read_text(encoding="utf-8")
old = '''send("scoreboard players set mp1 dl_shalu_kills 1", 0.3)
time.sleep(1.8)
g = cmd_out("scoreboard players get mp1 dl_gold", 0.4)
t = cmd_out("data get entity mp1 Tags", 0.4)
check("milestone_first_win_20gold", "has 20" in g and "dl_ms_1" in t, (g.strip()[:40], t[:120]))'''
new = '''send("scoreboard players set mp1 dl_shalu_kills 1", 0.3)
t = ""
g = ""
for _ in range(6):
    time.sleep(0.8)
    t = cmd_out("data get entity mp1 Tags", 0.35)
    if "dl_ms_1" in t:
        break
time.sleep(0.5)
g = cmd_out("scoreboard players get mp1 dl_gold", 0.4)
check("milestone_first_win_20gold", "has 20" in g and "dl_ms_1" in t, (g.strip()[:60], t[:120]))'''
assert old in s
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")
print("probe patched")
