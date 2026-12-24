# -*- coding: utf-8 -*-
"""V1.2.5：13 位 Boss 血量 ×25（同改 spawn_*.mcfunction 与 do_*.mcfunction 的 max_health 与 Health），并同步四处世界。"""
import re
import shutil
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
GAMEPLAY = ROOT / "work_gameplay"
DP_GEN = GAMEPLAY / "datapack" / "douluo_gameplay"
BOSS = DP_GEN / "data" / "douluo" / "functions" / "gameplay" / "boss"
BACKUP = GAMEPLAY / "backup" / ("pre_boss_hp25_" + time.strftime("%Y%m%d_%H%M%S"))
MUL = 25

ORIG = {
    "titan_ape": 340.0, "azure_bull_python": 360.0, "ice_scorpion": 460.0,
    "deep_sea_whale": 560.0, "hu_lie_na": 280.0, "xie_yue": 300.0, "yan": 260.0,
    "gu_rong": 520.0, "tang_hao": 720.0, "bo_sai_xi": 860.0, "tang_chen": 1100.0,
    "tang_san": 420.0, "bi_dong": 920.0,
}

changed = []
for key, orig in ORIG.items():
    target = orig * MUL
    for prefix in ("spawn_", "do_"):
        p = BOSS / f"{prefix}{key}.mcfunction"
        assert p.exists(), p
        old = p.read_text(encoding="utf-8")
        s = old
        m1 = re.search(r'Name:"minecraft:generic\.max_health",Base:([\d.]+)d', s)
        m2 = re.search(r'Health:([\d.]+)f', s)
        assert m1 and m2, f"pattern missing in {p.name}"
        cur_hp, cur_attr = float(m1.group(1)), float(m2.group(1))
        assert abs(cur_hp - cur_attr) < 1e-6, f"mismatch in {p.name}: {cur_hp} vs {cur_attr}"
        if abs(cur_hp - target) < 1e-6:
            print("already", p.name, target)
            continue
        assert abs(cur_hp - orig) < 1e-6, f"unexpected HP in {p.name}: {cur_hp} (orig {orig}, target {target})"
        new_hp = f"{target:.1f}"
        s = s.replace(m1.group(0), f'Name:"minecraft:generic.max_health",Base:{new_hp}d', 1)
        s = s.replace(m2.group(0), f"Health:{new_hp}f", 1)
        # 再次确认只剩目标值，且同文件没有重复的 max_health/Health 字段
        assert len(re.findall(r'Name:"minecraft:generic\.max_health"', s)) == 1
        assert len(re.findall(r'\bHealth:[\d.]+f', s)) == 1
        BACKUP.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, BACKUP / p.name)
        p.write_text(s, encoding="utf-8", newline="\n")
        changed.append((p.name, orig, target))
        print("updated", p.name, orig, "->", target, flush=True)

# 更新数据包描述，便于识别 V1.2.5 内容
mcmeta = DP_GEN / "pack.mcmeta"
t = mcmeta.read_text(encoding="utf-8")
import json
j = json.loads(t)
d = j["pack"]["description"]
if "Boss 血量 ×25" not in d:
    j["pack"]["description"] = d + " / Boss 血量 ×25"
    mcmeta.write_text(json.dumps(j, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("pack.mcmeta updated")

# 同步到四处世界（备份原数据包目录）
PROFILE = Path(r"D:\Program Files (x86)\mcAppData\profiles\斗罗大陆")
DIST = ROOT / "渐渐的斗罗之旅1.10测试版"
GEN_WORLD = ROOT / "work_gen6" / "world"
SRV = GAMEPLAY / "server_test"

def ignore_ds(src, names):
    return [n for n in names if n == "desktop.ini" or n.startswith(".")]

for world_dir, tag in ((PROFILE / "saves" / "斗罗大陆", "profile_save"),
                       (DIST / "saves" / "斗罗大陆", "dist_save"),
                       (GEN_WORLD, "gen_world"),
                       (SRV / "world", "server_test_world")):
    dst = world_dir / "datapacks" / "douluo_gameplay"
    assert dst.exists(), dst
    shutil.copytree(dst, BACKUP / f"datapack_{tag}", dirs_exist_ok=True)
    shutil.rmtree(dst)
    shutil.copytree(DP_GEN, dst, ignore=ignore_ds)
    print("synced", tag, "->", dst, flush=True)

print("DONE changed", len(changed), "backup", BACKUP)