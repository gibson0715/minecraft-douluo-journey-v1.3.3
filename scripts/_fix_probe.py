# -*- coding: utf-8 -*-
p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py"
s = open(p, encoding="utf-8").read()
rep = [
 ('return len(re.findall(r\'\\n\\t\\t\\tid: "\\d+"\', t))', 'return len(re.findall(r\'\\n\\t\\t\\tid: "[0-9A-F]+",\\n\\t\\t\\t(?:title|icon)\', t))'),
 ('for f in ["soulbone_5_5.json", "bonebox_5.json", "bonebox_random.json", "bonebox_0.json", "bonebox_4.json"]:',
  'for f in ["soulbone_5_5.json", "soulbone_0_5.json", "bonebox_1.json", "bonebox_2.json", "bonebox_3.json", "bonebox_4.json", "bonebox_5.json", "bonebox_random.json"]:'),
 ('check("static_workshop_no_id0_box", "百年魂骨匣" not in ws)',
  'ws_code = "\\n".join(l for l in ws.splitlines() if not l.strip().startswith("//"))\ncheck("static_workshop_no_id0_box", "百年魂骨匣" not in ws_code)'),
 ('check("static_shop_legacy_8_items", sl.count("new Item(") == 8 or sl.count("entry(") == 8, sl.count("new Item("))',
  'check("static_shop_legacy_8_items", sl.count("\\n        add(") == 8, sl.count("\\n        add("))'),
 ('sel = "@e[type=minecraft:zombie,tag=dl_shalu_opp,limit=1]"', 'sel = "@e[type=minecraft:husk,tag=dl_shalu_opp_a1,limit=1]"'),
 ('send("execute in douluo:slaughter_city run kill @e[type=minecraft:zombie,tag=dl_shalu_opp]", 0.3)', 'send("execute in douluo:slaughter_city run kill @e[type=minecraft:husk,tag=dl_shalu_opp]", 0.3)'),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("probe patched")
