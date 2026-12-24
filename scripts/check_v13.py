# -*- coding: utf-8 -*-
import pathlib
import re
import json
import sys

ROOT = pathlib.Path(r"D:\Users\32088\桌面\mc")
dp = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
rp = ROOT / "work_gameplay" / "resourcepack" / "Douluo_Gameplay"

# 1) 函数语法粗筛
bad = []
fn_dir = dp / "data" / "douluo" / "functions"
for f in dp.rglob("*.mcfunction"):
    for i, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"positioned \^ \^ [^\^]", l):
            bad.append((str(f), i, "local-coord", l[:140]))
        if re.search(r"positioned [~\d.\-]+ [~\d.\-]+ \^", l):
            bad.append((str(f), i, "mix-local", l[:140]))
        if "text:'" in l:
            seg = l.split("text:'", 1)[1]
            end = seg.find("'")
            inner = seg[:end] if end != -1 else seg
            if re.search(r"(?<!\\)\\[^\\]", inner):
                bad.append((str(f), i, "snbt-escape", l[:140]))
        # 引用的 function 是否存在
        m = re.search(r"/function\s+(douluo:[a-zA-Z0-9_./]+)", l)
        if m:
            ref = m.group(1).split(":", 1)[1]
            p = fn_dir / (ref + ".mcfunction")
            if not p.exists():
                bad.append((str(f), i, "missing-function", m.group(1)))
        # 直接 function 子命令
        for m2 in re.finditer(r"(?:^|\s|\[|\"value\":\")function\s+(douluo:[a-zA-Z0-9_./]+)", l):
            ref = m2.group(1).split(":", 1)[1]
            if not (fn_dir / (ref + ".mcfunction")).exists():
                bad.append((str(f), i, "missing-function2", m2.group(1)))
print("syntax/ref bad:", len(bad))
for b in bad[:40]:
    print("  ", b)

# 2) JSON 合法性
jerr = 0
for j in dp.rglob("*.json"):
    try:
        json.loads(j.read_text(encoding="utf-8"))
    except Exception as e:
        jerr += 1
        print("JSONERR", j, e)
print("datapack json errors:", jerr)

# 3) 客户端 SKILL_NAMES 与 dl_data 同步
sys.path.insert(0, str(ROOT / "work_gameplay" / "scripts"))
import dl_data
java = (ROOT / "work_uimod" / "src" / "client" / "java" / "com" / "douluo" / "ui" / "client" / "DouluoUiClient.java").read_text(encoding="utf-8")
block = java.split("SKILL_NAMES = {", 1)[1].split("};", 1)[0]
rows = re.findall(r"\{([^{}]*)\}", block)
jnames = [[s.strip().strip('"') for s in r.split(",")] for r in rows]
pynames = [w["skills"] for w in dl_data.WUHUN]
mismatch = [(i + 1, a, b) for i, (a, b) in enumerate(zip(pynames, jnames)) if a != b]
print("skill names match:", len(jnames) == 16 and not mismatch, "mismatch:", mismatch[:5])

# 4) 每个武魂 4 个技能函数存在
missing_skill = [f"w{w['id']}_s{i}" for w in dl_data.WUHUN for i in range(1, 5)
                 if not (fn_dir / "gameplay" / "skills" / f"w{w['id']}_s{i}.mcfunction").exists()]
print("missing skill functions:", missing_skill)

# 5) 资源包模型引用存在性
am = json.loads((rp / "assets" / "minecraft" / "models" / "item" / "amethyst_shard.json").read_text(encoding="utf-8"))
cmds = [o["predicate"]["custom_model_data"] for o in am["overrides"]]
need = list(range(6000, 6016)) + list(range(6100, 6103)) + list(range(7001, 7027)) + [4005]
miss_cmd = [c for c in need if c not in cmds]
print("amethyst overrides:", len(cmds), "missing cmds:", miss_cmd)
miss_model = []
for o in am["overrides"]:
    ref = o["model"].split(":", 1)[1]
    if not (rp / "assets" / "douluo" / "models" / (ref + ".json")).exists():
        miss_model.append(o["model"])
print("missing model json:", len(miss_model), miss_model[:10])

# 6) 关键函数存在
for fn in ["shalu/help.mcfunction", "shalu/on_enter.mcfunction", "gameplay/help.mcfunction",
           "gameplay/setup/world_story_npcs.mcfunction", "gameplay/boss/arena_enter_bi_dong.mcfunction"]:
    print("exists", fn, (dp / "data" / "douluo" / "functions" / fn).exists())