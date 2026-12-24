# -*- coding: utf-8 -*-
"""v29 修复：重建数据包 = v28 最终版基线（含 v22~v28 全部累积修复） + v29 十魂技增量。

背景：v29 构建时重跑了 gen_datapack.py，该生成器模板落后于 v28 最终数据包，
导致 toggle 临时标志位、修炼×3、前四魂技伤害/射程、魂兽掉落表、猎魂令删除、
Boss 模型 4188 等一系列 v22~v28 修复被回退。本脚本以 v28 末备份为基线，
只叠加 v29 真正新增的十魂技内容，并加入本轮「魂力恢复 ×2」调整。
"""
import re
import shutil
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
GOLD = ROOT / "work_gameplay" / "backup" / "pre_v29_20261222_030620" / "datapack_server_test_world_douluo_gameplay"
BROKEN = ROOT / "work_gameplay" / "backup" / "v29_broken_regen_20261222"

G = "data/douluo/functions/gameplay"


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def write(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8", newline="\n")


def main() -> None:
    # 0) 备份当前（被生成器回退过的）v29 数据包，保留 v29 新魂技文件作为叠加源
    if not BROKEN.exists():
        shutil.copytree(DP, BROKEN)

    # 1) 还原为 v28 最终基线
    if DP.exists():
        shutil.rmtree(DP)
    shutil.copytree(GOLD, DP)

    # 2) 叠加 v29 十魂技新增文件（只取槽位 5~10 的新函数）
    src_root = BROKEN
    copied = 0
    patterns = [
        r"w\d+_s(5|6|7|8|9|10)\.mcfunction$",
        r"(cast|try|fire|dispatch|break)_(5|6|7|8|9|10)\.mcfunction$",
        r"unlock_w\d+\.mcfunction$",
    ]
    for f in (src_root / G / "skills").iterdir():
        if not f.is_file():
            continue
        if any(re.search(p, f.name) for p in patterns):
            write(DP / G / "skills" / f.name, read(f))
            copied += 1
    print("skills overlaid:", copied)

    # items：十槽魂技令牌（1~4 为文案更新，5~10 为新增）
    for sub, pat in (("items/skill", r"(give|item)_\d+_\d+\.mcfunction$"),
                     ("items/refund", r"skill_\d+_\d+\.mcfunction$")):
        n = 0
        for f in (src_root / G / sub).iterdir():
            if f.is_file() and re.search(pat, f.name):
                write(DP / G / sub / f.name, read(f))
                n += 1
        print(sub, "overlaid:", n)
    # 回收：skill_refund（3005..3010）+ 各槽分发 skill_5..10（不拷 common_hunt_token）
    write(DP / G / "items/refund/skill_refund.mcfunction",
          read(src_root / G / "items/refund/skill_refund.mcfunction"))
    for i in range(5, 11):
        name = f"skill_{i}.mcfunction"
        write(DP / G / "items/refund" / name, read(src_root / G / "items/refund" / name))

    # rc_skill / panel / trigger：使用 v29 十槽版本
    for rel in ["items/rc_skill.mcfunction", "player/trigger.mcfunction"]:
        write(DP / G / rel, read(src_root / G / rel))
    for i in range(1, 17):
        rel = f"panel/w{i}.mcfunction"
        write(DP / G / rel, read(src_root / G / rel))

    # Boss 奖励文案（v29：魂环附带年份说明）——保留 v29 版本
    for f in (src_root / G / "boss").glob("reward_*.mcfunction"):
        write(DP / G / "boss" / f.name, read(f))
    for name in ("boss_titan_ape.json", "boss_azure_bull_python.json"):
        rel = f"data/douluo/loot_tables/entities/{name}"
        write(DP / rel, read(src_root / rel))

    # right_click：v28 版（无猎魂令 2212 分支）+ 3001..3010 识别
    p = DP / G / "items" / "right_click.mcfunction"
    s = read(p)
    assert "#cmd dl_tmp matches 3001..3004" in s
    s = s.replace("#cmd dl_tmp matches 3001..3004", "#cmd dl_tmp matches 3001..3010")
    write(p, s)

    # player/tick：追加 5~10 魂技冷却递减
    p = DP / G / "player" / "tick.mcfunction"
    s = read(p)
    anchor = "execute if score @s dl_cd_skill4 matches 1.. run scoreboard players remove @s dl_cd_skill4 1\n"
    assert anchor in s
    extra = "".join(
        f"execute if score @s dl_cd_skill{i} matches 1.. run scoreboard players remove @s dl_cd_skill{i} 1\n"
        for i in range(5, 11)
    )
    assert "dl_cd_skill10" not in s
    s = s.replace(anchor, anchor + extra)
    write(p, s)

    # player/first_join：追加 5~10 冷却初始化 + 文案 1~4 → 1~9、0
    p = DP / G / "player" / "first_join.mcfunction"
    s = read(p)
    anchor = "scoreboard players set @s dl_cd_skill4 0\n"
    assert anchor in s
    extra = "".join(f"scoreboard players set @s dl_cd_skill{i} 0\n" for i in range(5, 11))
    assert "dl_cd_skill10" not in s
    s = s.replace(anchor, anchor + extra)
    s = s.replace('"text":"1~4"', '"text":"1~9、0"')
    write(p, s)

    # load：追加 5~10 冷却计分项
    p = DP / G / "load.mcfunction"
    s = read(p)
    anchor = "scoreboard objectives add dl_cd_skill4 dummy\n"
    assert anchor in s
    extra = "".join(f"scoreboard objectives add dl_cd_skill{i} dummy\n" for i in range(5, 11))
    assert "dl_cd_skill10" not in s
    s = s.replace(anchor, anchor + extra)
    write(p, s)

    # 魂力恢复 ×2：1 点 / 20 tick(1 秒) → 1 点 / 10 tick(0.5 秒)
    p = DP / G / "mana" / "tick.mcfunction"
    s = read(p)
    assert s.count("dl_mana_regen matches 20..") == 2
    s = s.replace("dl_mana_regen matches 20..", "dl_mana_regen matches 10..")
    write(p, s)

    # help：在 v28 版基础上更新十魂技/160 条作弊的说明
    p = DP / G / "help.mcfunction"
    s = read(p)
    a = "前四环依次解锁四个魂技。"
    b = "第 1~9 魂环依次解锁第 1~9 魂技，九环圆满后自动解锁第 10 魂技（神技）。"
    assert a in s
    s = s.replace(a, b)
    a = "⑦ 魂技：数字键 1~4 直接释放，或长按 R 呼出屏幕左侧 10 格魂技侧边栏（滚轮上下选择 1~10 格，松开 R 释放；当前开放 1~4 魂技）；消耗魂力，魂力不足无法施展。"
    b = "⑦ 魂技：数字键 1~4 直接释放；5~10 长按 R 呼出屏幕左侧 10 格魂技侧边栏，滚轮上下选择后松开 R 释放（第 10 魂技需九环圆满）；消耗魂力，魂力不足无法施展。"
    assert a in s
    s = s.replace(a, b)
    a = "64 条魂技令牌"
    assert a in s
    s = s.replace(a, "160 条魂技令牌")
    write(p, s)

    print("DONE restore_v29_from_v28")


if __name__ == "__main__":
    main()