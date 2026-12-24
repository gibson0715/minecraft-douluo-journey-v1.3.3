# -*- coding: utf-8 -*-
"""v9 数据包静态校验：函数引用、JSON、进度引用、掉表引用、常见语法陷阱。"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "datapack" / "douluo_gameplay"
DATA = ROOT / "data"
errors = []
warns = []

# 1 JSON
for p in list(DATA.rglob("*.json")) + [ROOT / "pack.mcmeta"]:
    try:
        json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        errors.append(f"JSON bad: {p}: {e}")

fn_dir = DATA / "douluo" / "functions"
funcs = {}
for p in fn_dir.rglob("*.mcfunction"):
    key = str(p.relative_to(fn_dir))[:-11].replace("\\", "/")
    if key.startswith("gameplay/"):
        key = key[len("gameplay/"):]
    funcs[key] = p
print("functions:", len(funcs))

ref_re = re.compile(r"(?:run |^)function\s+([a-z0-9_.\-]+:[a-z0-9_./\-]+)")
sched_re = re.compile(r"schedule function\s+([a-z0-9_.\-]+:[a-z0-9_./\-]+)")
tag_re = re.compile(r"function\s+#([a-z0-9_.\-]+)")
for name, p in funcs.items():
    text = p.read_text(encoding="utf-8")
    for ln, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.strip().startswith("#"):
            continue
        # 粗略括号平衡（不检查引号内）
        if line.count("{") != line.count("}"):
            warns.append(f"brace imbalance {name}:{ln}: {line[:120]}")
        for m in ref_re.finditer(line):
            ns = m.group(1)
            if ns.startswith("douluo:gameplay/"):
                rel = ns.split(":", 1)[1]
                if rel.startswith("gameplay/"):
                    rel = rel[len("gameplay/"):]
                if rel not in funcs:
                    errors.append(f"missing function {ns} referenced in {name}:{ln}")
            elif ns.startswith("douluo:"):
                rel = ns.split(":", 1)[1]
                if rel.startswith("gameplay/"):
                    rel = rel[len("gameplay/"):]
                if rel not in funcs:
                    errors.append(f"missing function {ns} referenced in {name}:{ln}")
        for m in sched_re.finditer(line):
            ns = m.group(1)
            rel = ns.split(":", 1)[1]
            if rel.startswith("gameplay/"):
                rel = rel[len("gameplay/"):]
            if rel not in funcs:
                errors.append(f"missing scheduled function {ns} in {name}:{ln}")
        for m in tag_re.finditer(line):
            warns.append(f"function tag ref {m.group(1)} in {name}:{ln}")
        if "tellraw" in line and "@a ['" in line:
            errors.append(f"bad tellraw array quote in {name}:{ln}")
        if "execute if score @s dl_trigger matches 14" in line and name == "player/trigger":
            pass
        # 检查 selector 常见错误
        if "distance=.." in line and " at @s" not in line and "positioned" not in line and "@e" in line:
            warns.append(f"distance selector without at @s/positioned in {name}:{ln}")

# 2 boss advancement referenced by questbook
sys.path.insert(0, str(HERE))
import dl_quests
for ch in dl_quests.CHAPTERS:
    for q in ch["quests"]:
        t = q["task"]
        if t["type"] == "advancement":
            rel = t["advancement"].split(":", 1)[1]
            if not (DATA / "douluo" / "advancements" / (rel + ".json")).exists():
                errors.append(f"missing advancement {t['advancement']} for quest {q['qid']}")
        if t["type"] == "biome":
            b = t["biome"].split(":", 1)[1]
            if not (DATA / "douluo" / "worldgen" / "biome" / (b + ".json")).exists():
                warns.append(f"biome {b} not in gameplay datapack (belongs to dulo_teleport)")

# 3 任务奖励函数与 dl_quests 对应
for ch in dl_quests.CHAPTERS:
    for q in ch["quests"]:
        if q["reward_items"]:
            if ("rewards/" + q["qid"]) not in funcs:
                errors.append(f"missing reward function rewards/{q['qid']}")
# 4 掉落表
for m in re.finditer(r'DeathLootTable:\\?"([a-z0-9_:./\-]+)', "\n".join(p.read_text(encoding="utf-8") for p in funcs.values())):
    ns = m.group(1)
    if ns.startswith("douluo:"):
        rel = ns.split(":", 1)[1]
        if not (DATA / "douluo" / "loot_tables" / (rel + ".json")).exists():
            errors.append(f"missing loot table {ns}")

print("ERRORS:", len(errors))
for e in errors[:60]:
    print("  E", e)
print("WARNINGS:", len(warns))
for w in warns[:40]:
    print("  W", w)
if errors:
    sys.exit(1)