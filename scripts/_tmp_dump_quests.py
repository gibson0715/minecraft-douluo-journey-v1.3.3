# -*- coding: utf-8 -*-
import re, glob, os
for name in ["douluo_soto","douluo_empires","douluo_far","douluo_wuhun","douluo_tangmen"]:
    p = r"D:\Users\32088\桌面\mc\work_gameplay\ftbquests\quests\chapters\%s.snbt" % name
    s = open(p, encoding="utf-8").read()
    print("=====", name, "|", re.search(r'order_index: (\d+)', s).group(1), "|", re.search(r'title: "(.*?)"', s).group(1))
    for q in s.split("\t\t\t{"):
        pass
    # split quests roughly
    for m in re.finditer(r'id: "(2000[0-9A-F]+)",\s*\n\s*title: "(.*?)",.*?description: \[(.*?)\],\s*\n\s*tasks:', s, re.S):
        print("  %s | %s" % (m.group(1), m.group(2)))
        for line in re.findall(r'"(.*?)"', m.group(3)):
            print("      -", line)
