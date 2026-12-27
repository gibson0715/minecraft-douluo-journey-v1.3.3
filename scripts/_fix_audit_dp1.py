# -*- coding: utf-8 -*-
"""Terence 审计表 · 数据包批量修复（第一批：P0-2/5/6/15/17/18/19/20 + P2-13 探索音效）。"""
from pathlib import Path

R = Path(r"D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133")
DP = R / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
TP = R / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions"
changed = []


def sub(path, old, new, count=1):
    t = path.read_text(encoding="utf-8")
    n = t.count(old)
    assert n >= 1, f"NOT FOUND in {path.name}: {old[:80]}"
    if count:
        t = t.replace(old, new, count)
    else:
        t = t.replace(old, new)
    path.write_text(t, encoding="utf-8")
    changed.append(str(path.relative_to(R)))


# ---------- P0-2 海神九考 ----------
sub(DP / "seagod" / "begin_rebuild.mcfunction", "forceload add -68 -48 68 56", "forceload add -176 -176 176 176")
sub(DP / "seagod" / "finish_rebuild.mcfunction", "forceload remove -68 -48 68 56", "forceload remove -176 -176 176 176")
sub(DP / "seagod" / "tick_1.mcfunction", "if entity @s[y=-23,dy=2]", "if entity @s[y=-24,dy=1]")
(DP / "seagod" / "t7_display.mcfunction").write_text(
    "execute in douluo:seagod_realm run kill @e[type=minecraft:item_display,tag=dl_sg_trident_display]\n"
    'execute in douluo:seagod_realm run summon minecraft:item_display -95.5 -16.2 115.5 {Tags:["dl_sg_trident_display","dl_sg_trident_click","dl_sg_decor"],item:{id:"minecraft:trident",Count:1b},transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[2.4f,2.4f,2.4f]},view_range:64.0f}\n',
    encoding="utf-8")
changed.append("seagod/t7_display.mcfunction")

# ---------- P0-5 42 个地标传送补 execute in overworld ----------
tp_dir = TP / "tp"
n_tp = 0
for f in tp_dir.glob("*.mcfunction"):
    t = f.read_text(encoding="utf-8")
    if "execute in minecraft:overworld" in t:
        continue
    lines = []
    hit = False
    for l in t.splitlines():
        if l.strip().startswith("tp @s "):
            lines.append("execute in minecraft:overworld run " + l.strip())
            hit = True
        else:
            lines.append(l)
    if hit:
        f.write_text("\n".join(lines) + "\n", encoding="utf-8")
        n_tp += 1
changed.append(f"tp/*.mcfunction x{n_tp}")

# ---------- P0-6 跨维度选择器 ----------
sub(DP / "dungeon" / "exit_seagod.mcfunction",
    "execute in douluo:seagod_realm unless entity @e[type=minecraft:player] run function douluo:gameplay/seagod/cleanup_on_empty",
    "execute in douluo:seagod_realm positioned 0 -16 0 unless entity @a[distance=..60000] run function douluo:gameplay/seagod/cleanup_on_empty")
rt = DP / "tangmen" / "realm_tick.mcfunction"
t = rt.read_text(encoding="utf-8")
t = t.replace("execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=1}]",
              "execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=1},distance=..256]")
t = t.replace("execute in douluo:tangmen_realm unless entity @a[scores={dl_tm_fight=2}]",
              "execute in douluo:tangmen_realm positioned 0 -16 18 unless entity @a[scores={dl_tm_fight=2},distance=..256]")
rt.write_text(t, encoding="utf-8")
changed.append("tangmen/realm_tick.mcfunction")
lr = DP / "tangmen" / "leave_realm.mcfunction"
lt = lr.read_text(encoding="utf-8")
if "dl_tm_fight" not in lt:
    lt = lt.replace("tag @s remove dl_nofly", "tag @s remove dl_nofly\nscoreboard players set @s dl_tm_fight 0")
    lr.write_text(lt, encoding="utf-8")
    changed.append("tangmen/leave_realm.mcfunction")
sub(DP / "dungeon" / "exit_boss.mcfunction",
    "execute if score #arena dl_arena_busy matches 1 unless entity @a[tag=dl_in_arena] run function douluo:gameplay/boss/arena_reset",
    "execute if score #arena dl_arena_busy matches 1 positioned 0 0 0 unless entity @a[tag=dl_in_arena,distance=..60000] run function douluo:gameplay/boss/arena_reset")
# 同名 shalu/leave：douluo_teleport 版同步为 douluo_gameplay 版（含清 dl_shalu_fighting 与 arena_abort）
src_leave = (R / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "shalu" / "leave.mcfunction").read_text(encoding="utf-8")
(TP / "shalu" / "leave.mcfunction").write_text(src_leave, encoding="utf-8")
changed.append("teleport/shalu/leave")

# ---------- P0-15 hp_check 非法语法 ----------
hp = DP / "storyline" / "scarlet" / "hp_check.mcfunction"
t = hp.read_text(encoding="utf-8")
t = t.replace("scoreboard players operation #hp3 dl_boss_hp *= 3", "scoreboard players operation #hp3 dl_boss_hp *= #3 dl_const")
t = t.replace("scoreboard players operation #max2 dl_boss_hp *= 2", "scoreboard players operation #max2 dl_boss_hp *= #2 dl_const")
hp.write_text(t, encoding="utf-8")
changed.append("scarlet/hp_check")

# ---------- P0-17 出界免战白嫖 ----------
st = DP / "storyline" / "second_tick.mcfunction"
t = st.read_text(encoding="utf-8")
t = t.replace("execute as @a[tag=dl_story_pharmacy_hunt] at @s if score @s dl_story matches 8 unless entity",
              "execute as @a[tag=dl_story_pharmacy_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 8 unless entity")
t = t.replace("execute as @a[tag=dl_story_archive_hunt] at @s if score @s dl_story matches 9 unless entity",
              "execute as @a[tag=dl_story_archive_hunt] at @s if dimension minecraft:overworld if score @s dl_story matches 9 unless entity")
t = t.replace(",distance=..160]", "]")
st.write_text(t, encoding="utf-8")
changed.append("storyline/second_tick")
ts = DP / "tangmen" / "second_tick.mcfunction"
t = ts.read_text(encoding="utf-8")
t = t.replace(",distance=..128]", "]")
ts.write_text(t, encoding="utf-8")
changed.append("tangmen/second_tick")

# ---------- P0-18 夜溟战败死锁 ----------
et = DP / "player" / "extra_tick.mcfunction"
t = et.read_text(encoding="utf-8")
if "dl_story_boss_fight" not in t:
    if not t.endswith("\n"):
        t += "\n"
    t += "execute unless dimension douluo:scarlet_altar if entity @s[tag=dl_story_boss_fight] run tag @s remove dl_story_boss_fight\n"
    et.write_text(t, encoding="utf-8")
    changed.append("player/extra_tick")

# ---------- P0-19 九彩神女 lime_dye -> green_dye ----------
for nm in ("try_jiucai.mcfunction", "try_jiucai_ok.mcfunction"):
    f = DP / "god" / nm
    t = f.read_text(encoding="utf-8")
    assert "lime_dye" in t, nm
    f.write_text(t.replace("minecraft:lime_dye", "minecraft:green_dye"), encoding="utf-8")
    changed.append("god/" + nm)

# ---------- P0-20 辅助武魂双击 G 无限护盾：收回武魂不再清空 absorption ----------
off = DP / "wuhun" / "off.mcfunction"
t = off.read_text(encoding="utf-8")
if "effect clear @s minecraft:absorption" in t:
    t = t.replace("effect clear @s minecraft:absorption\n", "")
    off.write_text(t, encoding="utf-8")
    changed.append("wuhun/off(absorption)")

# ---------- P2-13 探索区域音效错误 ID ----------
n_v = 0
for f in (DP / "visit").glob("mark_*.mcfunction"):
    t = f.read_text(encoding="utf-8")
    if "ui.toast.in.master" in t:
        f.write_text(t.replace("minecraft:ui.toast.in.master", "minecraft:ui.toast.in"), encoding="utf-8")
        n_v += 1
changed.append(f"visit/mark_*.mcfunction x{n_v}")

print("\n".join(changed))
print("TOTAL", len(changed))