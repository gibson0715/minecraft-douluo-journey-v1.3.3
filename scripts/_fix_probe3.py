p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py"
s = open(p, encoding="utf-8").read()
old = '''send("scoreboard players set mp1 dl_shalu_kills 30", 0.3)
time.sleep(1.8)
t = cmd_out("data get entity mp1 Tags", 0.4)
amb = cmd_out("scoreboard players get mp1 dl_shalu_ambush", 0.4)
check("ambush_armed_at_30", "dl_amb_arm1" in t and "has 4" in amb, (t[:140], amb.strip()[:60]))'''
new = '''send("scoreboard players set mp1 dl_shalu_kills 30", 0.3)
t = ""
amb = ""
for _ in range(6):
    time.sleep(0.8)
    t = cmd_out("data get entity mp1 Tags", 0.35)
    amb = cmd_out("scoreboard players get mp1 dl_shalu_ambush", 0.35)
    if "dl_amb_arm1" in t and "has 4" in amb:
        break
check("ambush_armed_at_30", "dl_amb_arm1" in t and "has 4" in amb, (t[:140], amb.strip()[:60]))'''
assert old in s
s = s.replace(old, new)
# hellroad: tp 后再等久一点
old2 = 'send("execute in douluo:slaughter_city run tp mp1 0.5 40 -220 0 0", 0.5)\ntime.sleep(2.2)'
new2 = 'send("execute in douluo:slaughter_city run tp mp1 0.5 40 -220 0 0", 0.5)\ntime.sleep(2.6)'
assert old2 in s
s = s.replace(old2, new2)
open(p, "w", encoding="utf-8").write(s)
print("probe timing patched")
