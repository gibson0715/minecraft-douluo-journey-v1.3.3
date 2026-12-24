from pathlib import Path
p = Path(r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py")
t = p.read_text(encoding="utf-8")
old = '''send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)
send("tag mp1 remove dl_ms_1", 0.15)
send("tag mp1 remove dl_amb_arm1", 0.15)
send("scoreboard players set mp1 dl_gold 0", 0.2)
send("scoreboard players set mp1 dl_shalu_kills 1", 0.3)'''
new = '''send("scoreboard players set #shalu_tier dl_arena_busy 0", 0.2)
send("scoreboard players set mp1 dl_shalu_kills 0", 0.2)
time.sleep(1.4)
send("tag mp1 remove dl_ms_1", 0.2)
send("tag mp1 remove dl_amb_arm1", 0.2)
send("scoreboard players set mp1 dl_gold 0", 0.2)
time.sleep(0.2)
send("scoreboard players set mp1 dl_shalu_kills 1", 0.3)'''
assert old in t
p.write_text(t.replace(old, new), encoding="utf-8")
print("probe race fixed")
