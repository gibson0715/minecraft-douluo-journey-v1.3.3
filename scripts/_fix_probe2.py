p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py"
s = open(p, encoding="utf-8").read()
old = 'send("tag mp1 add dl_hellroad_clear", 0.2)\nsend("scoreboard players set mp1 dl_hr_active 0", 0.1)\nsend("tag mp1 remove dl_hr_active", 0.2)'
new = 'send("tag mp1 remove dl_hellroad_clear", 0.2)\nsend("tag mp1 remove dl_hr_boss", 0.2)\nsend("scoreboard players set mp1 dl_hr_active 0", 0.1)\nsend("tag mp1 remove dl_hr_active", 0.2)'
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("ok")
