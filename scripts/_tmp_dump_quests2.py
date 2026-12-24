# -*- coding: utf-8 -*-
import re
for name in ["douluo_bounty","douluo_beast_codex","douluo_master_codex","douluo_relics"]:
    p = r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\%s.snbt" % name
    s = open(p, encoding="utf-8").read()
    print("=====", name, "|", re.search(r'order_index: (\d+)', s).group(1), "|", re.search(r'title: "(.*?)"', s).group(1))
    for m in re.finditer(r'id: "(2000[0-9A-F]+)",\s*\n\s*title: "(.*?)",.*?description: \[(.*?)\],\s*\n\s*tasks:', s, re.S):
        print("  %s | %s" % (m.group(1), m.group(2)))
        for line in re.findall(r'"(.*?)"', m.group(3)):
            print("      -", line)
