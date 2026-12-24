# -*- coding: utf-8 -*-
"""V1.2.6：酒馆「血腥玛丽」由 1 个金锭改为 1 枚金魂币。
- 修改所有活跃存档与源的 shalu/setup.mcfunction：不再召唤原版村民老板（由 douluo_gameplay 的 3D NPC 血玛丽接管），并更新告示牌。
- 修改 FTB 任务书与生成脚本中的文案。
"""
import re
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")

SETUP_PATHS = [
    ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    ROOT / "渐渐的斗罗之旅1.10测试版" / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    ROOT / "work_gen6" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
]

SNBT_PATHS = [
    ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt",
    ROOT / "work_gameplay" / "server_test" / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt",
    ROOT / "渐渐的斗罗之旅1.10测试版" / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt",
    PROFILE / "config" / "ftbquests" / "quests" / "chapters" / "douluo_shalu.snbt",
]

PY_PATHS = [
    ROOT / "work_gameplay" / "scripts" / "dl_quests.py",
    ROOT / "work" / "gen2" / "shalu_pack.py",
]


def patch_setup(p: Path):
    if not p.exists():
        print("SKIP missing setup:", p)
        return
    text = p.read_text(encoding="utf-8")
    orig = text
    lines = text.splitlines()
    out = []
    changed_villager = False
    for line in lines:
        if "summon minecraft:villager" in line and "shalu_bartender" in line:
            out.append("execute in minecraft:overworld run kill @e[type=minecraft:villager,tag=shalu_bartender]")
            changed_villager = True
        else:
            out.append(line)
    text = "\n".join(out) + ("\n" if orig.endswith("\n") else "")
    text = text.replace("用 1 个金锭换一杯血腥玛丽", "用 1 枚金魂币换血腥玛丽")
    text = text.replace("右键酒馆老板", "靠近酒馆老板")
    if text != orig:
        p.write_text(text, encoding="utf-8")
    print("setup:", "OK" if text != orig else "UNCHANGED", "villager_removed=", changed_villager, p)


def patch_snbt(p: Path):
    if not p.exists():
        print("SKIP missing snbt:", p)
        return
    text = p.read_text(encoding="utf-8")
    orig = text
    text = text.replace("1 个金锭换「血腥玛丽」", "1 枚金魂币换「血腥玛丽」")
    text = text.replace("右键酒馆老板", "靠近酒馆老板")
    if text != orig:
        p.write_text(text, encoding="utf-8")
    print("snbt:", "OK" if text != orig else "UNCHANGED", p)


def patch_py(p: Path):
    if not p.exists():
        print("SKIP missing py:", p)
        return
    text = p.read_text(encoding="utf-8")
    orig = text
    text = text.replace("1 个金锭换「血腥玛丽」", "1 枚金魂币换「血腥玛丽」")
    text = text.replace("用 1 个金锭换一杯血腥玛丽", "用 1 枚金魂币换血腥玛丽")
    text = text.replace("右键酒馆老板", "靠近酒馆老板")
    if text != orig:
        p.write_text(text, encoding="utf-8")
    print("py:", "OK" if text != orig else "UNCHANGED", p)


def main():
    for p in SETUP_PATHS:
        patch_setup(p)
    for p in SNBT_PATHS:
        patch_snbt(p)
    for p in PY_PATHS:
        patch_py(p)


if __name__ == "__main__":
    main()