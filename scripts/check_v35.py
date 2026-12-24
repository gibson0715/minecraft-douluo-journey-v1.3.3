# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
FUN = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions"
GAME = FUN / "gameplay"
files = []
files += list((GAME / "storyline").glob("*.mcfunction"))
files += [GAME / "story" / f"ensure_story_{k}.mcfunction" for k in [
    "tavern_bloody", "shenghun_chief", "shenghun_courier", "nuoding_watchman", "suotuo_storyteller",
    "shrek_gatekeeper", "xingdou_herbalist", "lake_warden", "tiandou_captain", "qibao_apothecary",
    "wuhun_archivist", "pope_servant", "haishen_lampkeeper", "ice_scout", "shalu_spy"]]
files += [GAME / "story" / f"talk_{k}.mcfunction" for k in [
    "tavern_bloody", "chief", "courier", "watchman", "teller", "gatekeeper", "herbalist", "warden",
    "captain", "apothecary", "archivist", "servant", "lampkeeper", "scout", "spy"]]
files += [GAME / "story" / x for x in ["scan.mcfunction", "prompt_show.mcfunction", "talk_dispatch.mcfunction"]]
files += [GAME / x for x in ["load.mcfunction", "help.mcfunction", "help_cheats.mcfunction"]]
files += [GAME / "player" / "trigger.mcfunction", GAME / "global" / "second_tick.mcfunction", GAME / "setup" / "npc_list.mcfunction", GAME / "help_cheats" / "storyline.mcfunction"]
files = [f for f in files if f.exists()]

errs = []
for f in files:
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if s.startswith("#") or not s:
            continue
        # tellraw JSON 解析
        if "tellraw @s " in s:
            payload = s.split("tellraw @s ", 1)[1]
            try:
                obj = json.loads(payload)
            except Exception as e:
                errs.append(f"{f.name}:{i} tellraw JSON error: {e} | {payload[:120]}")
                continue
            def walk(o):
                if isinstance(o, dict):
                    if "clickEvent" in o:
                        val = o["clickEvent"].get("value", "")
                        if val.startswith("/trigger dl_trigger set "):
                            n = int(val.strip().split()[-1])
                            if not (n == 15 or 120 <= n <= 134 or 200 <= n <= 230):
                                errs.append(f"{f.name}:{i} bad trigger {n}")
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
            walk(obj)
        # selector bare token check
        for sel in re.findall(r"@[a-zA-Z]\[[^\]]*\]", s):
            inner = sel[sel.index("[") + 1:-1]
            for tok in inner.split(","):
                tok = tok.strip()
                if tok and "=" not in tok:
                    errs.append(f"{f.name}:{i} selector token without '=': {sel}")
        if "run run " in s:
            errs.append(f"{f.name}:{i} duplicated run")
        # 计分板名称长度
        for m in re.finditer(r"scoreboard objectives add ([A-Za-z0-9_]+)", s):
            if len(m.group(1)) > 16:
                errs.append(f"{f.name}:{i} objective too long: {m.group(1)}")

print("checked files:", len(files))
print("errors:", len(errs))
for e in errs[:80]:
    print(" -", e)
sys.exit(1 if errs else 0)