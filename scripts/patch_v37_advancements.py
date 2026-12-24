# -*- coding: utf-8 -*-
"""v37：为海神九考（开启 + 九考）与杀神领域完全觉醒补隐藏进度，供 FTB 任务书自动判定。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "datapack" / "douluo_gameplay" / "data" / "douluo"
ADV = ROOT / "advancements" / "gameplay"
FUN = ROOT / "functions" / "gameplay"

SIMPLE = {"criteria": {"granted": {"trigger": "minecraft:impossible"}}}


def write_adv(rel: str):
    path = ADV / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(SIMPLE, ensure_ascii=False) + "\n", encoding="utf-8")


# 进度：海神九考开启、九考各关、杀神领域完全觉醒
write_adv("seagod/start.json")
for i in range(1, 10):
    write_adv(f"seagod/trial_{i}.json")
write_adv("shalu/killing_domain_awaken.json")


def insert_after_first_line(rel: str, line: str):
    path = FUN / rel
    lines = path.read_text(encoding="utf-8").splitlines()
    if any(l.strip() == line for l in lines):
        print("skip existing:", rel)
        return
    lines.insert(1, line)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("patched:", rel)


insert_after_first_line("seagod/start_ok.mcfunction", "advancement grant @s only douluo:gameplay/seagod/start")
for i in range(1, 10):
    insert_after_first_line(f"seagod/pass_{i}.mcfunction", f"advancement grant @s only douluo:gameplay/seagod/trial_{i}")
insert_after_first_line("boss/reward_tang_chen.mcfunction", "advancement grant @s only douluo:gameplay/shalu/killing_domain_awaken")

# 数据包描述升级到 v37
meta = ROOT.parent.parent / "pack.mcmeta"
data = json.loads(meta.read_text(encoding="utf-8"))
data["pack"]["description"] = (
    "斗罗大陆 v37 玩法数据包（海神九考与独立海神领域 / 百胜杀神领域与唐晨觉醒 / "
    "魂兽生态分区与降密分层 / 主线《蚀魂暗线》5章 / 15 位剧情 NPC 与 4 结局 / "
    "16 武魂 160 魂技 / 13 Boss 血量×25 / 任务指引配套进度）"
)
meta.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("pack.mcmeta updated")