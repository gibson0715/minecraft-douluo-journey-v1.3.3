# -*- coding: utf-8 -*-
import re
from pathlib import Path
B = Path(r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions")
fixed = []
for p in list((B / "gameplay" / "shalu").rglob("*.mcfunction")) + [B / "shalu" / "help.mcfunction"]:
    s = p.read_text(encoding="utf-8")
    o = s
    s = re.sub(r'^(give .*?\}\})\s{2,}(\d+)\s*$', r'\1 \2', s, flags=re.M)
    if p.name == "tangchen_intro_check.mcfunction":
        s = s.replace("x=-70..70,y=8..42,z=-1320..-1180", "x=-70,y=8,z=-1320,dx=140,dy=34,dz=140")
    if p.name == "entry.mcfunction":
        s = s.replace("x=-8..8,y=38..46,z=-250..-206", "x=-8,y=38,z=-250,dx=16,dy=8,dz=44")
    if p.name == "help.mcfunction" and "shalu" == p.parent.name:
        lines = s.split("\n")
        out = []
        for ln in lines:
            if ln.startswith('tellraw @s {"text":"【黑市】') and not ln.rstrip().endswith("}"):
                ln = ln.rstrip() + '","italic":false,"color":"white"}'
            if '三段拦路恶灵，通关奖励 150 金魂币、8 魂环结晶、3 魂骨碎片（每位玩家限一次）。","italic":false,"color":"red"}","italic":false,"color":"white"}' in ln:
                ln = ln.replace('","italic":false,"color":"red"}","italic":false,"color":"white"}', '","italic":false,"color":"red"}')
            out.append(ln)
        s = "\n".join(out)
    if s != o:
        p.write_text(s, encoding="utf-8", newline="\n")
        fixed.append(str(p.relative_to(B)))
print("fixed", len(fixed), fixed)
