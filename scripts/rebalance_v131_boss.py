# -*- coding: utf-8 -*-
import re, shutil
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
BOSS = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / "boss"
BAK = ROOT / "work_gameplay" / "backup" / "boss_rebalance_20261223"
BAK.mkdir(parents=True, exist_ok=True)

# 方案甲：原著梯度（生命 / 攻击 / 入门门槛）
STATS = {
    "hu_lie_na": (7200, 14.0),
    "xie_yue": (8000, 15.0),
    "yan": (9500, 17.0),
    "tang_san": (14000, 21.0),
    "gu_rong": (28000, 27.0),
    "tang_hao": (46000, 34.0),
    "bo_sai_xi": (78000, 43.0),
    "bi_dong": (96000, 50.0),
    "tang_chen": (105000, 55.0),
    "ice_scorpion": (110000, 58.0),
    "titan_ape": (120000, 62.0),
    "azure_bull_python": (130000, 64.0),
    "deep_sea_whale": (180000, 78.0),
}
GATES = {
    "ice_scorpion": (40, 80),
    "deep_sea_whale": (50, 90),
}

def backup(p: Path):
    d = BAK / p.parent.relative_to(ROOT)
    d.mkdir(parents=True, exist_ok=True)
    dst = d / p.name
    if not dst.exists():
        shutil.copy2(p, dst)

for key, (hp, atk) in STATS.items():
    for prefix in ("spawn_", "do_"):
        p = BOSS / f"{prefix}{key}.mcfunction"
        txt = p.read_text(encoding="utf-8")
        backup(p)
        txt = re.sub(r'(max_health",Base:)[0-9.]+(d)', rf'\g<1>{float(hp):.1f}\g<2>', txt)
        txt = re.sub(r'(Health:)[0-9.]+(f)', rf'\g<1>{float(hp):.1f}\g<2>', txt)
        txt = re.sub(r'(attack_damage",Base:)[0-9.]+(d)', rf'\g<1>{float(atk):.1f}\g<2>', txt)
        p.write_text(txt, encoding="utf-8")
        print("stat", p.name, hp, atk)

for key, (old, new) in GATES.items():
    for name in (f"arena_try_{key}.mcfunction", f"use_{key}.mcfunction"):
        p = BOSS / name
        txt = p.read_text(encoding="utf-8")
        backup(p)
        txt = txt.replace(f"dl_power matches {old}..", f"dl_power matches {new}..")
        txt = txt.replace(f"dl_power matches ..{old - 1}", f"dl_power matches ..{new - 1}")
        # 提示文字
        txt = txt.replace(f"需要魂力达到 {old} 级", f"需要魂力达到 {new} 级")
        p.write_text(txt, encoding="utf-8")
        print("gate", p.name, old, "->", new)

# 帮助指令里的门槛描述
for rel, pairs in {
    "help_cheats/items.mcfunction": [("需魂力 40 级，在 极北之地", "需魂力 80 级，在 极北之地")],
}.items():
    p = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay" / rel
    if p.exists():
        txt = p.read_text(encoding="utf-8")
        backup(p)
        for a, b in pairs:
            txt = txt.replace(a, b)
        p.write_text(txt, encoding="utf-8")