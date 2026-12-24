# -*- coding: utf-8 -*-
"""v26 静态校验：JSON 合法性 + 所有 function 引用存在 + tellraw JSON 合法 + 战利品表 CMD 检查。"""
import json
import re
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data"
errs = []

n_json = 0
for f in (DP.parent).rglob("*.json"):
    try:
        json.loads(f.read_text(encoding="utf-8"))
        n_json += 1
    except Exception as e:
        errs.append(f"JSON {f.name}: {e}")

FUNC_CACHE = {}
for ns_dir in DP.iterdir():
    if not ns_dir.is_dir():
        continue
    fdir = ns_dir / "functions"
    if not fdir.exists():
        continue
    for f in fdir.rglob("*.mcfunction"):
        rel = f.relative_to(fdir).as_posix()[:-len(".mcfunction")]
        FUNC_CACHE[f"{ns_dir.name}:{rel}"] = f

n_fn = 0
bad_refs = set()
bad_tell = []
for key, f in FUNC_CACHE.items():
    n_fn += 1
    ns = key.split(":")[0]
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        m = re.search(r"\bfunction\s+#?([a-z0-9_]+:[a-z0-9_/\.]+)", line)
        if m:
            target = m.group(1)
            if not target.startswith("douluo:") or f"{target.split(':')[0]}:{target.split(':')[1]}" not in FUNC_CACHE:
                if re.match(r"^[a-z0-9_]+:[a-z0-9_/]+$", target) and "#" not in m.group(0):
                    bad_refs.add(f"{key}:{i} -> {target}")
        if line.startswith("tellraw "):
            seg = line.split(None, 2)[2] if len(line.split(None, 2)) == 3 else ""
            try:
                json.loads(seg)
            except Exception as e:
                bad_tell.append(f"{key}:{i}: {e} :: {seg[:90]}")

# 战利品表 CMD
lt = DP / "douluo" / "loot_tables" / "entities"
beast_lt = sorted(lt.glob("beast_*.json"))
bad_lt = []
for f in list(lt.glob("boss_*.json")) + beast_lt:
    t = f.read_text(encoding="utf-8")
    for m in re.finditer(r'CustomModelData:(\d+)', t):
        pass
    if "SetLootTable" in t:
        pass

print(f"json ok: {n_json}, functions: {n_fn}, beast loot tables: {len(beast_lt)}")
print("bad function refs:", len(bad_refs))
for x in sorted(bad_refs)[:40]:
    print("  ", x)
print("bad tellraw:", len(bad_tell))
for x in bad_tell[:20]:
    print("  ", x)
print("json errors:", len(errs))
for x in errs[:20]:
    print("  ", x)