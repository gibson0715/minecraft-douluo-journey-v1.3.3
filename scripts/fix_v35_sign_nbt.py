# -*- coding: utf-8 -*-
"""把 5 处活跃 shalu/setup.mcfunction 的酒馆告示牌 NBT 从 1.19 的 Text1..4 升级为 1.20.1 的 front_text.messages。"""
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"

TAVERN_SIGN_NBT = "{front_text:{messages:['{\"text\":\"▶ 玩法提示\",\"color\":\"dark_red\",\"bold\":true,\"italic\":false}','{\"text\":\"靠近酒馆老板\",\"color\":\"gray\",\"bold\":false,\"italic\":false}','{\"text\":\"用 1 枚金魂币换血腥玛丽\",\"color\":\"gray\",\"bold\":false,\"italic\":false}','{\"text\":\"在酒馆内饮下即可入城\",\"color\":\"dark_gray\",\"bold\":false,\"italic\":false}'],color:\"black\",has_glowing_text:0b},back_text:{messages:['','','',''],color:\"black\",has_glowing_text:0b},is_waxed:0b}"
NEW_LINE = "execute in minecraft:overworld run data merge block 1146 88 -2986 " + TAVERN_SIGN_NBT

targets = [
    ROOT / "work_shalu" / "datapack" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    PROFILE / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    DIST / "saves" / "斗罗大陆" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    ROOT / "work_gameplay" / "server_test" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
    ROOT / "work_gen6" / "world" / "datapacks" / "douluo_teleport" / "data" / "douluo" / "functions" / "shalu" / "setup.mcfunction",
]
for t in targets:
    lines = t.read_text(encoding="utf-8").splitlines()
    changed = False
    for i, l in enumerate(lines):
        if l.startswith("execute in minecraft:overworld run data merge block 1146 88 -2986 "):
            lines[i] = NEW_LINE
            changed = True
    if changed:
        t.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(("UPDATED  " if changed else "MISSING  ") + str(t))