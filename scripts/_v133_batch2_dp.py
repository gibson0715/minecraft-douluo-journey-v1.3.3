# -*- coding: utf-8 -*-
"""V1.3.3 第二批数据包改动：单技能单一伤害源 + 高环递增 + 七杀剑首轮 + Boss 血量 + 免伤窗口 + 回蓝 + 真身/附体 + 辅助魂力弹。"""
import re
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
SK = GP / "skills"
log = []

def r1(x):
    return round(x + 1e-9, 1)

# ---------------- 1) 单技能单一伤害源 + 高环递增 ----------------
SLOT_FACTOR = {1: 1.00, 2: 1.06, 3: 1.12, 4: 1.18, 5: 1.25, 6: 1.32, 7: 1.40, 8: 1.48, 9: 1.56, 10: 1.65}
DMG_RE = re.compile(r"run damage @s ([0-9.]+) (minecraft:[a-z_]+ by @p\[tag=dl_caster\])")
W5_FIXED = {1: 46.0, 3: 78.0, 4: 104.0, 5: 112.0, 6: 132.0, 7: 156.0, 8: 182.0, 9: 212.0, 10: 250.0}

def add_bolt(lines, wid, slot, value):
    # 纯辅助/无直伤技能补一发魂力弹，保证单人可推进
    line = ("tag @s add dl_caster\n"
            "execute at @s anchored eyes positioned ^ ^ ^6 as @e[type=!minecraft:player,type=!minecraft:item,"
            "type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,"
            "type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.2] "
            "@s run damage @s %.1f minecraft:magic by @p[tag=dl_caster]\n"
            "particle minecraft:end_rod ~ ~1 ~ 0.4 0.4 0.4 0.02 10\n"
            "tag @s remove dl_caster\n" % value)
    # 去掉文件末尾已有的 dl_caster 清理，再在末尾前插入
    body = "\n".join(lines)
    has_caster = "tag @s add dl_caster" in body
    out = []
    inserted = False
    for ln in lines:
        if ln.strip() == "tag @s remove dl_caster":
            continue
        out.append(ln)
    # 在最后一条粒子/音效后追加；若没有 dl_caster 则带 tag 包裹，否则直接补伤害
    if has_caster:
        bolt = [l for l in line.splitlines() if "tag @s" not in l]
    else:
        bolt = line.splitlines()
    return out + bolt + ["tag @s remove dl_caster"]

for wid in range(1, 17):
    for slot in range(1, 11):
        f = SK / ("w%d_s%d.mcfunction" % (wid, slot))
        if not f.exists():
            continue
        lines = f.read_text(encoding="utf-8").splitlines()
        # 特殊：w5_s2 定向剑气 0-20 格 每目标 64 单次
        if wid == 5 and slot == 2:
            env = ("execute at @s anchored eyes positioned ^ ^ ^%s as @e[type=!minecraft:player,type=!minecraft:item,"
                   "type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,"
                   "type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..%s] "
                   "run damage @s 64 minecraft:magic by @p[tag=dl_caster]")
            new = []
            added = False
            for ln in lines:
                if DMG_RE.search(ln):
                    if not added:
                        new.append(env % ("10.5", "3.9"))
                        new.append(env % ("17.5", "4.5"))
                        added = True
                    continue
                new.append(ln)
            lines = new
            log.append("w5_s2 -> 64 single-source stations x2")
            f.write_text("\n".join(lines) + "\n", encoding="utf-8")
            continue
        idxs = [i for i, ln in enumerate(lines) if DMG_RE.search(ln)]
        if idxs:
            vals = [float(DMG_RE.search(lines[i]).group(1)) for i in idxs]
            mx = max(vals)
            keep = idxs[vals.index(mx)]
            if wid == 5:
                target = W5_FIXED.get(slot, r1(mx * SLOT_FACTOR[slot]))
            else:
                target = r1(mx * SLOT_FACTOR[slot])
            m = DMG_RE.search(lines[keep])
            lines[keep] = lines[keep][:m.start(1)] + ("%.1f" % target) + lines[keep][m.end(1):]
            for i in reversed(idxs):
                if i != keep:
                    del lines[i]
            log.append("w%d_s%d: %d条 -> 1条 %.1f->%.1f" % (wid, slot, len(idxs), mx, target))
        else:
            value = r1(18 + slot * 4)
            lines = add_bolt(lines, wid, slot, value)
            log.append("w%d_s%d: 无直伤 -> 追加魂力弹 %.1f" % (wid, slot, value))
        # ---------------- 3) 七杀剑四技招架窗口收短 ----------------
        if wid == 5 and slot == 4:
            out = []
            for ln in lines:
                if "minecraft:speed 12 2" in ln:
                    ln = ln.replace("minecraft:speed 12 2", "minecraft:speed 3 2")
                if "minecraft:strength 12 2" in ln:
                    ln = ln.replace("minecraft:strength 12 2", "minecraft:strength 3 2")
                if "minecraft:resistance 12 2" in ln:
                    ln = ln.replace("minecraft:resistance 12 2", "minecraft:resistance 3 2")
                out.append(ln)
            lines = out
            log.append("w5_s4: 自身增益 12s -> 3s（短招架窗口）")
        f.write_text("\n".join(lines) + "\n", encoding="utf-8")

# ---------------- 2) 免伤窗口收窄（10 个高抗性技能） ----------------
RES_FIX = {
    "w16_s6.mcfunction": ("3", "4"),
    "w13_s8.mcfunction": ("6", "1"),
    "w13_s9.mcfunction": ("1", "4"),
    "w13_s10.mcfunction": ("5", "1"),
    "w15_s8.mcfunction": ("6", "1"),
    "w15_s9.mcfunction": ("2", "4"),
    "w15_s10.mcfunction": ("5", "1"),
    "w14_s9.mcfunction": ("3", "4"),
    "w14_s10.mcfunction": ("5", "1"),
    "w11_s9.mcfunction": ("3", "4"),
}
for fn, (dur, amp) in RES_FIX.items():
    f = SK / fn
    if not f.exists():
        log.append("MISSING resistance file " + fn)
        continue
    t = f.read_text(encoding="utf-8")
    t2 = re.sub(r"(effect give [^\n]*? minecraft:resistance )(\d+)( )(\d+)( true)",
                lambda m: m.group(1) + dur + m.group(3) + amp + m.group(5), t)
    f.write_text(t2, encoding="utf-8")
    log.append("RES %s -> dur %s amp %s" % (fn, dur, amp))

# ---------------- 4) Boss 血量与胡列娜中性载体 ----------------
BOSS_HP = {
    "hu_lie_na": (7200, 2800), "xie_yue": (8000, 2800), "yan": (9500, 3200),
    "tang_san": (14000, 4800), "gu_rong": (28000, 9400), "tang_hao": (46000, 11800),
    "bo_sai_xi": (78000, 17000), "bi_dong": (96000, 18600), "tang_chen": (105000, 23800),
    "ice_scorpion": (110000, 23800), "titan_ape": (120000, 23800),
    "azure_bull_python": (130000, 23800), "deep_sea_whale": (180000, 32500),
}
BOSS_DIR = GP / "boss"
for key, (old, new) in BOSS_HP.items():
    for prefix in ("spawn_", "do_"):
        f = BOSS_DIR / (prefix + key + ".mcfunction")
        if not f.exists():
            log.append("MISSING boss file " + f.name)
            continue
        t = f.read_text(encoding="utf-8")
        t = t.replace('Name:"minecraft:generic.max_health",Base:%d.0d' % old,
                      'Name:"minecraft:generic.max_health",Base:%d.0d' % new)
        t = t.replace("Health:%d.0f" % old, "Health:%d.0f" % new)
        if key == "hu_lie_na":
            t = t.replace("summon minecraft:witch", "summon minecraft:vindicator")
        f.write_text(t, encoding="utf-8")
    log.append("BOSS %s HP %d -> %d%s" % (key, old, new, " (witch->vindicator)" if key == "hu_lie_na" else ""))

# ---------------- 5) 回蓝 +floor(等级/20) ----------------
load = GP / "load.mcfunction"
t = load.read_text(encoding="utf-8")
if "dl_mana_extra" not in t:
    t = t.replace("scoreboard objectives add dl_mana_regen dummy",
                  "scoreboard objectives add dl_mana_regen dummy\nscoreboard objectives add dl_mana_extra dummy")
    load.write_text(t, encoding="utf-8")
    log.append("load: +dl_mana_extra")
mana = GP / "mana" / "tick.mcfunction"
t = mana.read_text(encoding="utf-8").rstrip("\n")
if "dl_mana_extra" not in t:
    extra = (
        "\n# v1.3.3 回蓝：自然 2/s + floor(等级/20)/s（20级+1 40级+2 60级+3 80级+4）"
        "\nexecute if score @s dl_mana < @s dl_mana_max run scoreboard players add @s dl_mana_extra 1"
        "\nexecute if score @s dl_mana_extra matches 20.. run scoreboard players set @s dl_mana_extra 0"
        "\nexecute if score @s dl_mana_extra matches 0 if score @s dl_power matches 20.. run scoreboard players add @s dl_mana 1"
        "\nexecute if score @s dl_mana_extra matches 0 if score @s dl_power matches 40.. run scoreboard players add @s dl_mana 1"
        "\nexecute if score @s dl_mana_extra matches 0 if score @s dl_power matches 60.. run scoreboard players add @s dl_mana 1"
        "\nexecute if score @s dl_mana_extra matches 0 if score @s dl_power matches 80.. run scoreboard players add @s dl_mana 1"
        "\nexecute if score @s dl_mana > @s dl_mana_max run scoreboard players operation @s dl_mana = @s dl_mana_max"
    )
    mana.write_text(t + extra + "\n", encoding="utf-8")
    log.append("mana/tick: +floor(level/20) regen")

# ---------------- 6) 真身 / 附体 ----------------
zt = GP / "wuhun" / "tick.mcfunction"
t = zt.read_text(encoding="utf-8")
t = t.replace("execute as @a[tag=dl_possessing] run tag @s remove dl_possessing\n", "")
t = t.replace("execute as @a[tag=dl_zhenshining] run tag @s remove dl_zhenshining\n", "")
zt.write_text(t, encoding="utf-8")
log.append("wuhun/tick: 不再每秒清除 dl_possessing / 真身标记")

(GP / "zhen" / "begin.mcfunction").write_text(
    "tag @s add dl_zhen_on\n"
    "scoreboard players set @s dl_zhen_time 300\n"
    "scoreboard players set @s dl_cd_true 1200\n"
    "title @s actionbar {\"text\":\"★ 武魂真身 · 15 秒（普攻与魂技伤害 ×1.20）\",\"italic\":false,\"color\":\"gold\",\"bold\":true}\n",
    encoding="utf-8")
(GP / "zhen" / "end.mcfunction").write_text(
    "tag @s remove dl_zhen_on\n"
    "title @s actionbar {\"text\":\"武魂真身结束（冷却 60 秒）\",\"italic\":false,\"color\":\"gray\"}\n",
    encoding="utf-8")
log.append("zhen/begin+end: 15s / 60s 冷却 / dl_zhen_on")

off = GP / "wuhun" / "off.mcfunction"
t = off.read_text(encoding="utf-8")
t = t.replace("tag @s remove dl_zhenshining", "tag @s remove dl_zhen_on\nscoreboard players set @s dl_zhen_time 0")
off.write_text(t, encoding="utf-8")

BEAST_FORMS = [2, 3, 4, 6, 8, 9, 11, 12, 16]
for w in BEAST_FORMS:
    f = GP / "wuhun" / ("on_form_%d.mcfunction" % w)
    if not f.exists():
        continue
    t = f.read_text(encoding="utf-8")
    if "dl_possessing" not in t:
        f.write_text("tag @s add dl_possessing\n" + t, encoding="utf-8")
        log.append("on_form_%d: +dl_possessing" % w)

for f in sorted(SK.glob("w*_s*.mcfunction")):
    t = f.read_text(encoding="utf-8")
    if "真身" in t and "dl_zhen_time" not in t:
        lines = t.splitlines()
        # 在 dl_caster 行后插入真身激活
        for i, ln in enumerate(lines):
            if "tag @s add dl_caster" in ln:
                lines.insert(i + 1, "execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin")
                break
        else:
            lines.insert(0, "execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin")
        f.write_text("\n".join(lines) + "\n", encoding="utf-8")
        log.append("trueform hook: " + f.name)

(ROOT / "work_gameplay" / "scripts" / "v133_batch2_dp_log.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
print("changes:", len(log))
for x in log[:8]:
    print(" ", x)
print("...")
for x in log[-8:]:
    print(" ", x)