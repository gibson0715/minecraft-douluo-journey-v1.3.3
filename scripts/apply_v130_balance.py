# -*- coding: utf-8 -*-
"""
V1.3.0 战力体系平衡补丁（Java 侧数值见 GrowthManager / BossSkillManager / SoulBeastManager / SoulBoneData / SoulBoneManager）：
  1) 13 位 Boss 血量 / 攻击按挑战梯度整体加强（spawn_* / do_* 两份文件同步）；
  2) 大明（天青牛蟒） / 二明（泰坦巨猿）挑战等级 20 → 80（arena_try / use / 挑战令 / 帮助文本同步）；
  3) 玩家魂环被动 health_boost 降一档（40 级 3 环时 +8HP → +4HP）；
  4) 修为「溢出保留」：去掉 refresh / resolve / 吸环 的清零；位阶上限处仍可累计修为；
  5) 新增 train/gain_award：魂兽 / Boss / FTB 任务奖励的统一发放入口（由模组或命令奖励调用）。
运行：python apply_v130_balance.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DP = os.path.abspath(os.path.join(HERE, "..", "datapack", "douluo_gameplay", "data", "douluo"))
FN = os.path.join(DP, "functions", "gameplay")
BOSS = os.path.join(FN, "boss")

# key: (old_hp, new_hp, old_atk, new_atk, 倍率说明)
BOSS_SCALE = {
    "hu_lie_na": (7000, 8050, 11.0, 12.7, "Lv.20 档 ×1.15"),
    "xie_yue": (7500, 8625, 13.0, 15.0, "Lv.20 档 ×1.15"),
    "yan": (6500, 7800, 12.0, 14.4, "Lv.25 档 ×1.20"),
    "tang_san": (10500, 13125, 15.0, 18.8, "Lv.30 档 ×1.25"),
    "ice_scorpion": (11500, 14950, 16.0, 20.8, "Lv.40 档 ×1.30"),
    "deep_sea_whale": (14000, 18900, 15.0, 20.3, "Lv.50 档 ×1.35"),
    "gu_rong": (13000, 17550, 14.0, 18.9, "Lv.50 档 ×1.35"),
    "tang_hao": (18000, 25200, 18.0, 25.2, "Lv.60 档 ×1.40"),
    "bo_sai_xi": (21500, 31175, 17.0, 24.7, "Lv.70 档 ×1.45"),
    "bi_dong": (23000, 34500, 18.0, 27.0, "Lv.75 档 ×1.50"),
    "tang_chen": (27500, 42625, 20.0, 31.0, "Lv.80 档 ×1.55"),
    "titan_ape": (8500, 25500, 13.0, 39.0, "二明·Lv.80 档 ×3.00"),
    "azure_bull_python": (9000, 27000, 14.0, 42.0, "大明·Lv.80 档 ×3.00"),
}


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def fmt(v):
    return str(int(v)) + ".0" if float(v).is_integer() else str(v)


def patch_boss_files():
    changed = []
    for key, (ohp, nhp, oatk, natk, tag) in BOSS_SCALE.items():
        for name in (f"spawn_{key}.mcfunction", f"do_{key}.mcfunction"):
            p = os.path.join(BOSS, name)
            s = read(p)
            pairs = [
                ('{Name:"minecraft:generic.max_health",Base:%sd}' % fmt(ohp),
                 '{Name:"minecraft:generic.max_health",Base:%sd}' % fmt(nhp)),
                ("Health:%sf" % fmt(ohp), "Health:%sf" % fmt(nhp)),
                ('{Name:"minecraft:generic.attack_damage",Base:%sd}' % fmt(oatk),
                 '{Name:"minecraft:generic.attack_damage",Base:%sd}' % fmt(natk)),
            ]
            hit = 0
            for old, new in pairs:
                if old in s:
                    hit += s.count(old)
                    s = s.replace(old, new)
            if hit == 0:
                raise SystemExit(f"[FAIL] {name}: 未找到旧数值 {ohp}/{oatk}")
            write(p, s)
        changed.append((key, tag))
    return changed


def patch_big_two_gate():
    """大明 / 二明挑战等级 20 → 80。只在泰坦巨猿 / 天青牛蟒相关文件中替换。"""
    for fn in ("arena_try_titan_ape.mcfunction", "use_titan_ape.mcfunction",
               "arena_try_azure_bull_python.mcfunction", "use_azure_bull_python.mcfunction"):
        p = os.path.join(BOSS, fn)
        s = read(p)
        s2 = s.replace("matches ..19", "matches ..79").replace("matches 20..", "matches 80..").replace("达到 20 级", "达到 80 级")
        if s2 == s:
            raise SystemExit(f"[FAIL] {fn}: 未找到 20 级门槛")
        write(p, s2)

    # 挑战令 Lore
    for key in ("titan_ape", "azure_bull_python"):
        p = os.path.join(FN, "items", "refund", f"bt_{key}.mcfunction")
        s = read(p)
        s2 = s.replace("推荐魂力：20 级", "推荐魂力：80 级")
        if s2 == s:
            raise SystemExit(f"[FAIL] bt_{key}: 未找到推荐魂力")
        write(p, s2)

    # 帮助文本（help_cheats 由 gen_help_cheats.py 生成，这里直接同步产物；生成器数据表同步改）
    hc = os.path.join(FN, "help_cheats")
    p = os.path.join(hc, "boss1.mcfunction")
    out = []
    n = 0
    for line in read(p).splitlines():
        if ("泰坦巨猿" in line or "天青牛蟒" in line) and "20 级" in line:
            line = line.replace("需魂力 20 级", "需魂力 80 级").replace("魂力 20 级", "魂力 80 级")
            n += 1
        out.append(line)
    if n < 4:
        raise SystemExit(f"[FAIL] boss1.mcfunction 只替换了 {n} 行")
    write(p, "\n".join(out) + "\n")

    p = os.path.join(hc, "items.mcfunction")
    out = []
    n = 0
    for line in read(p).splitlines():
        if ("bt_titan_ape" in line or "bt_azure_bull_python" in line) and "需魂力 20 级" in line:
            line = line.replace("需魂力 20 级", "需魂力 80 级")
            n += 1
        out.append(line)
    if n < 2:
        raise SystemExit(f"[FAIL] items.mcfunction 只替换了 {n} 行")
    write(p, "\n".join(out) + "\n")

    # 生成器数据表（保持源码与产物同步，供以后重跑）
    gp = os.path.join(HERE, "gen_help_cheats.py")
    s = read(gp)
    s = s.replace('("titan_ape", "泰坦巨猿", "星斗大森林·中心湖", 20,', '("titan_ape", "泰坦巨猿", "星斗大森林·中心湖", 80,')
    s = s.replace('("azure_bull_python", "天青牛蟒", "星斗大森林·中心湖", 20,', '("azure_bull_python", "天青牛蟒", "星斗大森林·中心湖", 80,')
    write(gp, s)


def patch_passive_tick():
    p = os.path.join(FN, "ring", "passive_tick.mcfunction")
    s = read(p)
    old = "\n".join([
        "effect give @a[scores={dl_rings=1..2}] minecraft:health_boost 4 0 true",
        "effect give @a[scores={dl_rings=3..4}] minecraft:health_boost 4 1 true",
        "effect give @a[scores={dl_rings=5..6}] minecraft:health_boost 4 2 true",
        "effect give @a[scores={dl_rings=7..8}] minecraft:health_boost 4 3 true",
        "effect give @a[scores={dl_rings=9}] minecraft:health_boost 4 4 true",
    ])
    new = "\n".join([
        "# v1.3.0 战力平衡：魂环生命被动整体降一档（3 环魂宗 +4HP、6 环 +8HP、8 环 +12HP、9 环 +16HP）",
        "effect give @a[scores={dl_rings=1..3}] minecraft:health_boost 4 0 true",
        "effect give @a[scores={dl_rings=4..6}] minecraft:health_boost 4 1 true",
        "effect give @a[scores={dl_rings=7..8}] minecraft:health_boost 4 2 true",
        "effect give @a[scores={dl_rings=9}] minecraft:health_boost 4 3 true",
    ])
    assert old in s, "passive_tick 旧内容不匹配"
    write(p, s.replace(old, new))


def patch_train_overflow_keep():
    # refresh：去掉达到上限清零
    p = os.path.join(FN, "train", "refresh.mcfunction")
    s = read(p)
    line = "execute if score @s dl_power >= @s dl_cap run scoreboard players set @s dl_exp 0"
    assert line in s, "refresh 清零行缺失"
    s = s.replace("\n" + line, "")
    write(p, s)

    # resolve：去掉达到上限清零
    p = os.path.join(FN, "train", "resolve.mcfunction")
    s = read(p)
    line = "execute if score @s dl_power >= @s dl_cap run scoreboard players set @s dl_exp 0"
    assert line in s, "resolve 清零行缺失"
    s = s.replace(line + "\n", "")
    write(p, s)

    # gain：达到等级上限时修为也照常累计（溢出保留），不再用 dl_gain_ok 拦截
    p = os.path.join(FN, "train", "gain.mcfunction")
    write(p, "\n".join([
        "# v1.3.0 溢出保留：达到当前魂力上限时修为不再清零 / 丢弃，照常累计，吸收魂环提高上限后自动结算升级",
        "function douluo:gameplay/train/refresh",
        "scoreboard players operation @s dl_exp += #gain dl_tmp2",
        "function douluo:gameplay/train/resolve",
    ]) + "\n")

    # 吸环：不再清零修为；提高上限后立刻把已攒下的修为结算升级
    for i in range(1, 10):
        p = os.path.join(FN, "ring", f"fill_{i}.mcfunction")
        s = read(p)
        old = "scoreboard players set @s dl_exp 0\nfunction douluo:gameplay/train/refresh\n"
        new = ("# v1.3.0 溢出保留：吸环不再清零修为（上限提高后自动结算升级）\n"
               "function douluo:gameplay/train/refresh\nfunction douluo:gameplay/train/resolve\n")
        assert old in s, f"fill_{i} 结构不符"
        write(p, s.replace(old, new))


def write_gain_award():
    p = os.path.join(FN, "train", "gain_award.mcfunction")
    tell = ('tellraw @s [{"text":"修为 +","color":"aqua","italic":false},'
            '{"score":{"name":"#gain_award","objective":"dl_tmp"},"color":"yellow"},'
            '{"text":"  →  魂力 Lv.","color":"aqua","italic":false},'
            '{"score":{"name":"@s","objective":"dl_power"},"color":"gold"},'
            '{"text":"（","color":"gray"},{"score":{"name":"@s","objective":"dl_exp"},"color":"gray"},'
            '{"text":" / ","color":"gray"},{"score":{"name":"@s","objective":"dl_exp_need"},"color":"gray"},'
            '{"text":"）","color":"gray"}]')
    write(p, "\n".join([
        "# v1.3.0：魂兽 / Boss 击杀与 FTB 任务奖励的统一修为入口（调用前把数值写入 #gain_award dl_tmp，再 execute as <玩家> run 本函数）",
        "function douluo:gameplay/train/refresh",
        "execute if score #gain_award dl_tmp matches 1.. run scoreboard players operation @s dl_exp += #gain_award dl_tmp",
        "function douluo:gameplay/train/resolve",
        tell,
    ]) + "\n")


def main():
    changed = patch_boss_files()
    patch_big_two_gate()
    patch_passive_tick()
    patch_train_overflow_keep()
    write_gain_award()
    for key, tag in changed:
        print(f"boss {key:20s} {tag}")
    print("done")


if __name__ == "__main__":
    main()