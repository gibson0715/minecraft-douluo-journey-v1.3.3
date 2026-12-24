p = r"D:\Users\32088\桌面\mc\work_gameplay\scripts\probe_v132.py"
s = open(p, encoding="utf-8").read()
old = '''send("scoreboard objectives list", 0.6)
obj_out = cmd_out("scoreboard objectives list", 0.6)
check("runtime_objective_combat_power", "dl_combat_power" in obj_out)
check("runtime_objective_shalu_new", all(x in obj_out for x in ["dl_shalu_ambush", "dl_hr_active", "dl_hr_stage", "dl_hr_timer"]))'''
new = '''obj_out = ""
for _ in range(8):
    obj_out += " " + cmd_out("scoreboard objectives list", 0.8)
    time.sleep(0.4)
    if "dl_combat_power" in obj_out and "dl_hr_timer" in obj_out:
        break
check("runtime_objective_combat_power", "dl_combat_power" in obj_out, obj_out[-160:])
check("runtime_objective_shalu_new", all(x in obj_out for x in ["dl_shalu_ambush", "dl_hr_active", "dl_hr_stage", "dl_hr_timer"]), [x for x in ["dl_shalu_ambush", "dl_hr_active", "dl_hr_stage", "dl_hr_timer"] if x not in obj_out])'''
assert old in s
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched")
