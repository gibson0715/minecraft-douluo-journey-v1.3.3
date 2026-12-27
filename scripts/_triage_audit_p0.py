# -*- coding: utf-8 -*-
"""Terence 审计表 triage：逐项核对当前仓库（V1.4.1 工作树）是否已修。"""
import re, subprocess, sys
from pathlib import Path

R = Path(r"D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133")
SRC = R / "mod" / "src"
DP = R / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
TP = R / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions"


def read(p):
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def grep(pat, base=None, globs=("*.java", "*.mcfunction", "*.json")):
    """return list of 'relpath:lineno: line'"""
    res = []
    base = Path(base or R)
    if base.is_file():
        t = read(base)
        for i, l in enumerate(t.splitlines(), 1):
            if re.search(pat, l):
                res.append(f"{str(base.relative_to(R))}:{i}: {l.strip()[:150]}")
        return res
    for g in globs:
        for f in base.rglob(g):
            if not f.is_file():
                continue
            t = read(f)
            for i, l in enumerate(t.splitlines(), 1):
                if re.search(pat, l):
                    res.append(f"{str(f.relative_to(R))}:{i}: {l.strip()[:150]}")
    return res


def show(tag, hits, n=4):
    print(f"\n### {tag}  [{len(hits)} hits]")
    for h in hits[:n]:
        print("   ", h)


# P0-0
show("P0-0 worldborder 命令", grep(r"worldborder|BorderSize|WorldBorder", SRC))
show("P0-0 ArenaAtlas ORIGIN", grep(r"ORIGIN\s*=", SRC))
# P0-1
show("P0-1 add dl_choosing", grep(r"add dl_choosing|addCommandTag\(\"dl_choosing\"\)"))
# P0-2
print("\n### P0-2 seagod")
print("   begin_rebuild:", read(DP / "seagod" / "begin_rebuild.mcfunction").strip()[:300].replace("\n", " | "))
h = grep(r"forceload", DP / "seagod"); print("   seagod forceload hits:", len(h))
h = grep(r"y=-23,dy=2", DP / "seagod"); print("   tick_1 y=-23,dy=2:", len(h))
h = grep(r"seagod/t7_display|t7_display", DP); print("   t7_display refs:", h[:2])
h = grep(r"dl_sg_trident_click", DP); print("   dl_sg_trident_click:", len(h), h[:2])
# P0-3
show("P0-3 PlayerStage MATERIALS", grep(r"MATERIALS\s*=", SRC))
show("P0-3 SeagodArmor getName", grep(r"getName|seagod", SRC / "main/java/com/douluo/ui/SeagodArmor.java"))
# P0-4
show("P0-4 CustomItems INFOS potions", grep(r"INFOS\.put\(CMD_(MANA|HEAL|ANTIDOTE)", SRC))
show("P0-4 CMD_MANA_POTION 定义/引用", grep(r"CMD_MANA_POTION|CMD_HEAL_POTION|CMD_ANTIDOTE|CMD_NINE_TURN|九转", SRC))
# P0-5
show("P0-5 tangmen/load forceload", grep(r"forceload", DP / "tangmen"))
show("P0-5 tp/* 缺 execute in overworld", [x for x in grep(r"^tp @s", TP) if "tp/" in x][:6])
tp_files = list((TP / "tp").glob("*.mcfunction")) if (TP / "tp").exists() else []
n_in = sum(1 for f in tp_files if "execute in minecraft:overworld" in read(f))
print(f"   tp/*.mcfunction total={len(tp_files)} with_overworld={n_in}")
show("P0-5 scarlet ensure_arena", grep(r"forceload", DP / "storyline" / "scarlet"))
# P0-6
show("P0-6 exit_seagod:15", grep(r"cleanup_on_empty|unless entity", DP / "dungeon" / "exit_seagod.mcfunction"))
show("P0-6 leave_realm dl_tm_fight", grep(r"dl_tm_fight", DP / "tangmen" / "leave_realm.mcfunction"))
show("P0-6 realm_tick:2-7", grep(r"dl_tm_fight", DP / "tangmen" / "realm_tick.mcfunction"))
show("P0-6 shalu_leave dup", [str(p.relative_to(R)) + f" ({len(read(p))}B)" for p in R.rglob("shalu/leave.mcfunction")])
# P0-7
show("P0-7 douluo_beast requires", grep(r"douluo_beast\"\)\.requires|\"douluo_beast\"", SRC))
show("P0-7 douluo_shop checks", grep(r"douluo_shop|noteModalOpen|reopenDialog", SRC))
show("P0-7 ShopManager handleBuy", grep(r"inArena|isSpectator|isAlive|isAbsorbing|dl_in_arena", SRC / "main/java/com/douluo/ui/ShopManager.java"))
show("P0-7 ProfessionManager craft", grep(r"inArena|isSpectator|isAlive|isAbsorbing", SRC / "main/java/com/douluo/ui/ProfessionManager.java"))
# P0-8
show("P0-8 BONUS_CACHE", grep(r"BONUS_CACHE", SRC / "main/java/com/douluo/ui/SoulBoneManager.java"))
# P0-9
show("P0-9 WuhunManager SAVED", grep(r"SAVED|ensureWeapon|restore\(|isWuhunWeapon", SRC / "main/java/com/douluo/ui/WuhunManager.java"))
show("P0-9 SoulToolManager deposit", grep(r"isWuhunWeapon|deposit\(|slot < 0|slot > 40|<= 40", SRC / "main/java/com/douluo/ui/SoulToolManager.java"))
# P0-10
show("P0-10 currentTimeMillis", grep(r"currentTimeMillis|nanoTime", SRC / "main/java/com/douluo/ui"))
# P0-12
show("P0-12 MobOverlayRenderer tags/invisible", grep(r"getCommandTags|isInvisibleTo|HostileEntity|hasCustomName|ZOGLIN", SRC / "client/java/com/douluo/ui/client/MobOverlayRenderer.java"))
show("P0-12 SoulBeastManager ZOGLIN", grep(r"ZOGLIN|setInvisible|INVISIBILITY", SRC / "main/java/com/douluo/ui/SoulBeastManager.java"))
show("P0-12 CombatInput acquire", grep(r"HostileEntity|BossStage\.has", SRC / "client/java/com/douluo/ui/client/CombatInput.java"))
# P0-13
show("P0-13 withWorld", grep(r"withWorld\(", SRC))
# P0-14
show("P0-14 TangmenManager withLevel", grep(r"withLevel|withSilent", SRC / "main/java/com/douluo/ui/TangmenManager.java"))
show("P0-14 useQiluo", grep(r"withLevel|withSilent|execute .*douluo:gameplay", SRC / "main/java/com/douluo/ui/SoulBoneManager.java"))
# P0-15
show("P0-15 hp_check", grep(r".", DP / "storyline" / "scarlet" / "hp_check.mcfunction", globs=("*.mcfunction",)))
# P0-16
show("P0-16 WuhunManager ensureWeapon body", [])
# P0-17
show("P0-17 storyline second_tick", grep(r"distance=\.\.", DP / "storyline" / "second_tick.mcfunction"))
show("P0-17 tangmen second_tick", grep(r"distance=\.\.", DP / "tangmen" / "second_tick.mcfunction"))
# P0-18
show("P0-18 extra_tick", grep(r".", DP / "player" / "extra_tick.mcfunction", globs=("*.mcfunction",)))
# P0-19
show("P0-19 try_jiucai dye", grep(r"lime_dye|green_dye", DP / "god" / "try_jiucai.mcfunction"))
# P0-20
show("P0-20 dl_cd_possess", grep(r"dl_cd_possess"))