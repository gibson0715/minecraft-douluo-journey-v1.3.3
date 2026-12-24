# -*- coding: utf-8 -*-
"""64 个核心魂技（16 武魂 × 4 魂技）的独立机制与特效生成。

v13 重做：每个武魂的四个魂技都拥有独立的名称、作用方式、数值、控制/位移/治疗/领域逻辑与视觉粒子，
不再共用同一套“近战伤害 → 自身增益 → 范围伤害 → 大招”模板。
"""
import math

from dl_data import WUHUN_BY_ID, DIRECTIONS

ENEMY_TYPES = (
    "type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,"
    "type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,"
    "type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem"
)

ELEM_PARTICLE = {
    "metal": "minecraft:crit",
    "lightning": "minecraft:electric_spark",
    "fire": "minecraft:flame",
    "holy": "minecraft:end_rod",
    "nature": "minecraft:happy_villager",
    "poison": "minecraft:item_slime",
    "shadow": "minecraft:soul_fire_flame",
    "support": "minecraft:totem_of_undying",
    "food": "minecraft:heart",
    "agile": "minecraft:cloud",
}
# 1.20.1 状态效果数字 ID（用于滞留型区域云）
EFF = {
    "speed": 1, "slowness": 2, "haste": 3, "strength": 5, "instant_health": 6, "instant_damage": 7,
    "jump_boost": 8, "nausea": 9, "regeneration": 10, "resistance": 11, "fire_resistance": 12,
    "invisibility": 14, "blindness": 15, "night_vision": 16, "hunger": 17, "weakness": 18,
    "poison": 19, "wither": 20, "health_boost": 21, "absorption": 22, "saturation": 23,
    "glowing": 24, "levitation": 25, "slow_falling": 28,
}
NEG_EFFECTS = ["poison", "wither", "slowness", "weakness", "blindness", "nausea", "hunger", "levitation", "mining_fatigue"]


def esel(r, extra=""):
    return "@e[" + ENEMY_TYPES + f",distance=..{r}" + extra + "]"


def dmg(r, amount, dtype="minecraft:player_attack", extra=""):
    return f"execute as {esel(r, extra)} at @s run damage @s {amount} {dtype} by @p[tag=dl_caster]"


def dmg_point(dist, r, amount, dtype="minecraft:magic"):
    """在施法者朝向 dist 格处对 r 范围内敌人造成伤害（用于剑气/光束/落点）。"""
    return (f"execute at @s anchored eyes positioned ^ ^ ^{dist} as {esel(r)} "
            f"run damage @s {amount} {dtype} by @p[tag=dl_caster]")


def eapply(r, eff, sec, amp, extra=""):
    return f"effect give {esel(r, extra)} minecraft:{eff} {sec} {amp} true"


def papply(target, eff, sec, amp, hide=True):
    return f"effect give {target} minecraft:{eff} {sec} {amp} {'true' if hide else ''}".strip()


def pull(r, dist=1.2, times=1):
    return [f"execute as {esel(r)} at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^{dist}"
            for _ in range(times)]


def launch(r, blocks=1.4, times=1):
    return [f"execute as {esel(r)} at @s run tp @s ~ ~{blocks} ~" for _ in range(times)]


def dash(blocks):
    return f"execute at @s rotated ~ 0 positioned ^ ^ ^{blocks} run tp @s ~ ~ ~"


def dust(w, r=2.0, h=1.0, v=1.5, count=50, speed=0.08):
    rr, gg, bb = w["color"]
    return (f"particle minecraft:dust {rr:.2f} {gg:.2f} {bb:.2f} 1.35 ~ ~{h} ~ "
            f"{r} {v} {r} {speed} {count}")


def elem(w, r=2.0, h=1.0, v=1.5, count=30, speed=0.06):
    return f"particle {ELEM_PARTICLE.get(w['element'], 'minecraft:crit')} ~ ~{h} ~ {r} {v} {r} {speed} {count}"


def circle_dust(w, r=3.0, n=4, y=0.4, count=18):
    rr, gg, bb = w["color"]
    lines = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x = round(r * math.cos(a), 2)
        z = round(r * math.sin(a), 2)
        lines.append(
            f"execute at @s positioned ~{x} ~{y} ~{z} run particle minecraft:dust {rr:.2f} {gg:.2f} {bb:.2f} 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 {count}")
    return lines


def line_fx(w, dist=10, step=1.6, count=8, y_off=0.0):
    rr, gg, bb = w["color"]
    lines = []
    d = step
    while d <= dist:
        lines.append(
            f"execute at @s anchored eyes positioned ^ ^ ^{d:.1f} run particle minecraft:dust {rr:.2f} {gg:.2f} {bb:.2f} 1.4 ~ ~{y_off} ~ 0.22 0.22 0.22 0.02 {count}")
        d += step
    return lines


def aec(dist, radius, sec, effects, forward=5.0):
    """在面前 forward 格召唤滞留效果云；effects: [(name, amp, sec), ...]"""
    parts = []
    for eff, amp, dur in effects:
        parts.append("{Id:%db,Amplifier:%db,Duration:%d}" % (EFF[eff], amp, dur * 20))
    nbt = ("{Duration:%d,WaitTime:0,ReapplicationDelay:20,Radius:%.2ff,Effects:[%s]}"
           % (sec * 20, radius, ",".join(parts)))
    return f"execute at @s rotated ~ 0 positioned ^ ^ ^{forward:.1f} run summon minecraft:area_effect_cloud ~ ~1 ~ {nbt}"


def cleanse_team(r, neg=True, extra=None):
    lines = []
    if neg:
        for eff in (extra or NEG_EFFECTS):
            lines.append(f"effect clear @a[distance=..{r}] minecraft:{eff}")
    return lines


def team_buff(r, entries):
    return [papply(f"@a[distance=..{r}]", eff, sec, amp) for eff, sec, amp in entries]


def sig(w, slot):
    """每个魂技独立的施法起手粒子与音效。"""
    wd = w
    name = wd["skills"][slot - 1]
    col = DIRECTIONS[wd["dir"]][1]
    el = wd["sound"]
    lines = [
        'title @s actionbar {"text":"◆ ' + name + '","color":"' + col + '","bold":true}',
        f"playsound douluo:skill_{el} player @a ~ ~ ~ 1.15 1.0",
    ]
    return lines


def OPS(wid, slot):
    w = WUHUN_BY_ID[wid]
    el = w["element"]
    lines = sig(w, slot)
    body = []  # 机制行（自动加施法者标签）
    fx = []    # 额外粒子/表现

    # 每个第四魂技都召出本命武魂 3D 精模，但战场机制完全按武魂定制
    if slot == 4:
        lines.insert(1, "function douluo:gameplay/skills/vfx_ult")
        lines.append("playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15")

    # ================================================================ 1 昊天锤
    if wid == 1:
        if slot == 1:  # 泰坦之锤：正面重砸 + 击倒震荡
            body = [dmg_point(3.2, 2.6, 14), dmg(3.8, 5, "minecraft:mob_attack"), eapply(3.8, "slowness", 4, 2), eapply(3.8, "weakness", 4, 0)]
            fx = [dust(w, r=2.2, h=0.8, v=1.4, count=70), "particle minecraft:crit ~ ~0.8 ~ 2 0.6 2 0.2 30", "particle minecraft:explosion ~ ~0.4 ~ 0.4 0.2 0.4 0 1"]
        elif slot == 2:  # 昊天护体：重甲护盾 + 反震减速
            body = [papply("@s", "resistance", 14, 2), papply("@s", "absorption", 14, 3), papply("@s", "slowness", 4, 0),
                    eapply(4.5, "slowness", 5, 1)]
            fx = [dust(w, r=1.5, h=1.0, v=1.4, count=55), "particle minecraft:end_rod ~ ~1 ~ 0.7 1.1 0.7 0.04 18"] + circle_dust(w, 1.7, 4, 0.2, 18)
        elif slot == 3:  # 乱披风锤法：四段叠锤连击，最后一击挑飞
            body = [dmg(4.0, 4, "minecraft:player_attack"), dmg(4.6, 5, "minecraft:mob_attack"),
                    dmg(5.2, 6, "minecraft:magic"), dmg(5.8, 7, "minecraft:player_attack"),
                    eapply(5.8, "slowness", 6, 2)] + launch(4.6, 1.0)
            fx = [dust(w, r=2.6, h=0.8, v=1.4, count=60), dust(w, r=3.2, h=0.9, v=1.5, count=70),
                  dust(w, r=3.8, h=1.0, v=1.6, count=80), "particle minecraft:crit ~ ~1 ~ 3.5 1 3.5 0.16 45"] + circle_dust(w, 4.2, 5, 0.25, 22)
        else:  # 大须弥锤·炸环：消耗式爆发，巨力击飞 + 自身霸体
            body = [dmg(9.0, 30, "minecraft:player_attack"), dmg(5.5, 10, "minecraft:magic"),
                    eapply(9.0, "slowness", 8, 2), eapply(9.0, "weakness", 8, 1),
                    papply("@s", "strength", 12, 2), papply("@s", "resistance", 12, 2), papply("@s", "absorption", 12, 3)] + launch(7.0, 1.6)
            fx = [dust(w, r=4.8, h=1.2, v=2.0, count=120), "particle minecraft:explosion ~ ~1 ~ 1.5 0.8 1.5 0 4"] + circle_dust(w, 6.0, 8, 0.3, 34)

    # ================================================================ 2 蓝电霸王龙
    elif wid == 2:
        if slot == 1:  # 雷霆龙爪：前冲 + 连续爪击
            body = [dash(3), dmg_point(2.2, 3.0, 11), dmg(4.2, 5, "minecraft:magic", extra=",limit=3"), eapply(4.2, "slowness", 4, 1)]
            fx = line_fx(w, 6, 1.5, 7) + [dust(w, r=1.8, h=1.0, v=1.2, count=45), elem(w, 2.4, 1.0, 1.2, 45, 0.15)]
        elif slot == 2:  # 雷霆万钧：贯穿雷光束
            body = [dmg_point(5, 2.2, 9), dmg_point(10, 3.0, 13), eapply(10, "slowness", 5, 2), eapply(10, "glowing", 8, 0)]
            fx = line_fx(w, 12, 1.4, 10) + [elem(w, 4.5, 1.2, 1.4, 70, 0.2)]
        elif slot == 3:  # 龙之怒：龙威增益 + 四向落雷
            body = [papply("@s", "strength", 12, 1), papply("@s", "speed", 12, 2), papply("@s", "resistance", 12, 0),
                    dmg(6.0, 12, "minecraft:magic"), eapply(6.0, "slowness", 4, 1)]
            fx = circle_dust(w, 4.8, 8, 0.3, 28) + [dust(w, r=3.5, h=1.5, v=2.0, count=75), elem(w, 4.0, 1.5, 1.8, 60, 0.2)]
        else:  # 蓝电霸王龙真身：雷龙落地 + 三连落雷领域
            body = [dmg(6.0, 16, "minecraft:magic"), dmg(8.5, 14, "minecraft:lightning_bolt"),
                    aec(4, 3.6, 5, [("slowness", 1, 5), ("weakness", 0, 5)], 5.5),
                    papply("@s", "strength", 14, 2), papply("@s", "speed", 14, 1), papply("@s", "resistance", 14, 1)]
            fx = [aec(4, 3.6, 5, [("glowing", 0, 5)], 5.5)] + line_fx(w, 9, 1.5, 8) + circle_dust(w, 5.5, 6, 0.3, 34) + [elem(w, 5.0, 1.4, 2.0, 90, 0.25)]

    # ================================================================ 3 邪火凤凰
    elif wid == 3:
        if slot == 1:  # 凤凰火线：直线灼烧
            body = [dmg_point(5, 2.0, 8, "minecraft:on_fire"), dmg_point(10, 2.2, 9, "minecraft:on_fire"),
                    eapply(10, "slowness", 4, 1)]
            fx = line_fx(w, 12, 1.2, 12) + [elem(w, 2.5, 1.0, 1.2, 55, 0.08)]
        elif slot == 2:  # 凤凰啸天击：升空俯冲 + 火焰冲击波
            body = ["tp @s ^ ^4.2 ^-1.0", papply("@s", "slow_falling", 8, 0), papply("@s", "fire_resistance", 10, 0),
                    dmg(5.5, 14, "minecraft:on_fire", extra=",limit=6"), dmg_point(8, 4.0, 5, "minecraft:magic")]
            fx = line_fx(w, 8, 1.3, 14) + [dust(w, r=3.4, h=0.5, v=1.0, count=65), elem(w, 3.6, 0.7, 1.2, 60, 0.1)]
        elif slot == 3:  # 浴火重生：强效自愈 + 火域灼敌
            body = [papply("@s", "instant_health", 1, 2), papply("@s", "regeneration", 10, 2), papply("@s", "fire_resistance", 24, 0),
                    papply("@s", "absorption", 12, 2), "effect clear @s minecraft:wither", "effect clear @s minecraft:poison",
                    aec(1, 3.4, 6, [("slowness", 1, 2)], 5.0)]
            fx = [dust(w, r=2.2, h=1.2, v=1.8, count=80), elem(w, 1.8, 1.4, 1.6, 55, 0.07)] + circle_dust(w, 3.2, 6, 0.2, 26)
        else:  # 邪火凤凰真身：凤凰火海 + 持续再生
            body = [dmg(7.5, 20, "minecraft:on_fire"), dmg(4.5, 8, "minecraft:magic"),
                    aec(5, 4.2, 7, [("slowness", 1, 4), ("weakness", 0, 4)], 5.0),
                    papply("@s", "fire_resistance", 20, 0), papply("@s", "regeneration", 12, 1), papply("@s", "absorption", 12, 2)]
            fx = [dust(w, r=4.6, h=1.2, v=2.0, count=110), elem(w, 5.0, 1.5, 2.0, 120, 0.1)] + circle_dust(w, 5.8, 8, 0.3, 36)

    # ================================================================ 4 白虎
    elif wid == 4:
        if slot == 1:  # 白虎烈光波：穿透光束 + 标记
            body = [dmg_point(4, 1.8, 8), dmg_point(9, 2.4, 11), dmg_point(14, 2.8, 12), eapply(14, "glowing", 10, 0)]
            fx = line_fx(w, 14, 1.6, 9) + [elem(w, 2.2, 1.2, 1.6, 55, 0.1)]
        elif slot == 2:  # 白虎护身障：高额护盾与抗击退
            body = [papply("@s", "absorption", 14, 3), papply("@s", "resistance", 14, 2), papply("@s", "health_boost", 10, 1),
                    "effect clear @s minecraft:slowness", "effect clear @s minecraft:weakness"]
            fx = [dust(w, r=1.8, h=1.1, v=1.5, count=60), "particle minecraft:end_rod ~ ~1 ~ 0.9 1.1 0.9 0.05 22"] + circle_dust(w, 1.9, 4, 0.2, 20)
        elif slot == 3:  # 白虎金刚变：狂暴强化 + 威压吼退
            body = [papply("@s", "strength", 14, 2), papply("@s", "speed", 14, 1), papply("@s", "resistance", 14, 1),
                    papply("@s", "health_boost", 12, 2), eapply(6.5, "weakness", 8, 1), eapply(6.5, "slowness", 6, 1)]
            fx = [dust(w, r=3.6, h=1.2, v=1.5, count=85)] + circle_dust(w, 4.4, 8, 0.3, 30) + [elem(w, 4.0, 1.0, 1.2, 40, 0.12)]
        else:  # 白虎流星雨：多段落点轰炸
            body = [dmg(8.5, 24, "minecraft:player_attack"), dmg(5.5, 8, "minecraft:magic"),
                    eapply(8.5, "slowness", 6, 2), eapply(8.5, "weakness", 6, 1)]
            fx = []
            for i in range(6):
                a = i * math.pi / 3
                x, z = round(math.cos(a) * 4.8, 1), round(math.sin(a) * 4.8, 1)
                fx.append(f"execute at @s positioned ~{x} ~1.0 ~{z} run particle minecraft:dust {w['color'][0]:.2f} {w['color'][1]:.2f} {w['color'][2]:.2f} 1.6 ~ ~ ~ 1.2 2.0 1.2 0.12 22")
            fx += [dust(w, r=4.8, h=1.2, v=2.0, count=100)] + circle_dust(w, 6.2, 8, 0.3, 34)

    # ================================================================ 5 七杀剑
    elif wid == 5:
        if slot == 1:  # 七杀剑斩：近身重斩 + 破甲流血
            body = [dmg_point(3.0, 3.4, 13), dmg(4.2, 4, "minecraft:player_attack"), eapply(4.2, "wither", 4, 0), eapply(4.2, "slowness", 4, 1)]
            fx = [dust(w, r=2.4, h=1.0, v=1.8, count=65), "particle minecraft:sweep_attack ~ ~1 ~ 2.2 0.8 2.2 0 4"]
        elif slot == 2:  # 剑气纵横：三向扇形飞剑
            body = [dmg_point(6, 2.6, 8), dmg_point(10, 3.0, 11), eapply(10, "slowness", 4, 1), eapply(10, "wither", 3, 0)]
            fx = []
            for yaw in (-16, 0, 16):
                for d in (2.5, 5.0, 7.5, 10.0):
                    fx.append(f"execute at @s rotated ~{yaw} ~ anchored eyes positioned ^ ^ ^{d} run particle minecraft:dust {w['color'][0]:.2f} {w['color'][1]:.2f} {w['color'][2]:.2f} 1.5 ~ ~ ~ 0.18 0.18 0.18 0.02 7")
            fx.append("particle minecraft:sweep_attack ~ ~1 ~ 4 1 4 0 6")
        elif slot == 3:  # 七杀剑意：人剑合一增益 + 破空穿刺
            body = [papply("@s", "speed", 12, 2), papply("@s", "strength", 12, 1), papply("@s", "absorption", 12, 2),
                    dmg_point(7, 1.8, 10), dmg_point(13, 2.5, 12, "minecraft:player_attack"), eapply(13, "glowing", 10, 0)]
            fx = line_fx(w, 14, 1.2, 10) + [dust(w, r=1.4, h=1.2, v=2.0, count=55), "particle minecraft:end_rod ~ ~1 ~ 1 1.6 1 0.05 24"]
        else:  # 七杀剑阵：六剑环身 + 持续剑气领域
            body = [dmg(7.5, 20, "minecraft:player_attack"), dmg(4.6, 8, "minecraft:magic"),
                    eapply(7.5, "wither", 6, 1), eapply(7.5, "slowness", 6, 2),
                    papply("@s", "speed", 12, 2), papply("@s", "strength", 12, 1), papply("@s", "resistance", 12, 1),
                    aec(1, 4.0, 6, [("slowness", 1, 3)], 5.0)]
            fx = circle_dust(w, 4.6, 10, 0.3, 28) + [dust(w, r=4.8, h=1.2, v=2.0, count=100), "particle minecraft:sweep_attack ~ ~1 ~ 5 1.2 5 0 10"]

    # ================================================================ 6 六翼天使
    elif wid == 6:
        if slot == 1:  # 圣光斩：圣光弧斩 + 显形
            body = [dmg_point(3.2, 3.4, 11, "minecraft:magic"), dmg(4.8, 4, "minecraft:magic"), eapply(4.8, "glowing", 8, 0), eapply(4.8, "weakness", 4, 0)]
            fx = [dust(w, r=2.4, h=1.2, v=1.6, count=60), "particle minecraft:end_rod ~ ~1 ~ 2.0 1.4 2.0 0.08 30"]
        elif slot == 2:  # 天使之翼：滑翔疾行 + 净化自身
            body = [papply("@s", "slow_falling", 20, 0), papply("@s", "speed", 12, 2), papply("@s", "jump_boost", 12, 2),
                    "effect clear @s minecraft:slowness", "effect clear @s minecraft:weakness", dash(4)]
            fx = [dust(w, r=1.8, h=1.2, v=1.5, count=55), "particle minecraft:end_rod ~ ~1 ~ 1.2 1.4 1.2 0.06 28"] + circle_dust(w, 1.8, 6, 0.1, 16)
        elif slot == 3:  # 圣光普照：群体治疗 + 灼伤邪恶
            body = team_buff(9, [("instant_health", 1, 1), ("regeneration", 8, 1)]) + cleanse_team(9, True, ["poison", "wither", "blindness", "weakness"]) + [
                dmg(7.5, 10, "minecraft:magic"), eapply(7.5, "glowing", 10, 0), eapply(7.5, "weakness", 6, 1)]
            fx = [dust(w, r=3.8, h=1.2, v=1.2, count=80), "particle minecraft:end_rod ~ ~1 ~ 3.0 1.5 3.0 0.1 40"] + circle_dust(w, 4.6, 6, 0.25, 24)
        else:  # 六翼天使真身：大范围圣域，群体守护与审判
            body = team_buff(10, [("instant_health", 1, 2), ("regeneration", 10, 2), ("resistance", 12, 2), ("absorption", 12, 3)]) + cleanse_team(10) + [
                dmg(8.5, 20, "minecraft:magic"), eapply(8.5, "glowing", 12, 0), eapply(8.5, "weakness", 8, 1), eapply(8.5, "slowness", 6, 1)]
            fx = [dust(w, r=4.8, h=1.4, v=1.5, count=110), "particle minecraft:end_rod ~ ~1.2 ~ 4.2 1.8 4.2 0.12 70"] + circle_dust(w, 6.0, 8, 0.3, 32)

    # ================================================================ 7 蓝银皇
    elif wid == 7:
        if slot == 1:  # 蓝银缠绕：远中距藤蔓拖拽 + 缠绕
            body = [dmg(7.5, 7, "minecraft:magic"), eapply(7.5, "slowness", 7, 4), eapply(7.5, "weakness", 5, 1)] + pull(7.5, 0.8, 2)
            fx = line_fx(w, 8, 1.6, 8) + [dust(w, r=3.6, h=0.5, v=0.8, count=55), elem(w, 3.4, 0.6, 0.8, 24, 0.05)]
        elif slot == 2:  # 蓝银囚笼：前向囚笼，强禁锢 + 毒蚀
            body = [dmg_point(5, 3.8, 9, "minecraft:magic"), eapply(8.8, "slowness", 9, 6), eapply(8.8, "weakness", 7, 1),
                    eapply(8.8, "poison", 7, 1), eapply(8.8, "glowing", 9, 0)]
            fx = []
            for dy in (0.2, 0.9, 1.6, 2.3):
                fx.append(f"execute at @s rotated ~ 0 positioned ^ ^ ^5 run particle minecraft:dust {w['color'][0]:.2f} {w['color'][1]:.2f} {w['color'][2]:.2f} 1.5 ~ ~{dy} ~ 2.2 0.02 2.2 0.02 40")
            fx += [dust(w, r=3.0, h=1.0, v=1.5, count=60)]
        elif slot == 3:  # 蓝银霸王枪：贯穿长枪 + 拖拽破防
            body = [dmg_point(5, 1.6, 11, "minecraft:player_attack"), dmg_point(11, 2.4, 15, "minecraft:player_attack"),
                    eapply(11, "weakness", 6, 1), eapply(11, "slowness", 5, 2)] + pull(11, 0.9, 1)
            fx = line_fx(w, 12, 1.0, 12) + [dust(w, r=1.5, h=1.2, v=1.2, count=45)]
        else:  # 蓝银皇真身：大型藤蔓领域，群体禁锢 + 持续毒蚀
            body = [dmg(9.0, 18, "minecraft:magic"), eapply(9.0, "slowness", 10, 6), eapply(9.0, "poison", 10, 2),
                    eapply(9.0, "weakness", 8, 1), aec(1, 4.2, 8, [("slowness", 2, 3), ("poison", 1, 2)], 5.0),
                    papply("@s", "regeneration", 12, 1), papply("@s", "absorption", 12, 2)]
            fx = circle_dust(w, 5.2, 12, 0.35, 30) + [dust(w, r=5.2, h=1.0, v=1.5, count=95), elem(w, 4.8, 0.8, 1.4, 45, 0.06)]

    # ================================================================ 8 碧磷蛇皇
    elif wid == 8:
        if slot == 1:  # 毒牙噬咬：近身双咬 + 剧毒
            body = [dmg_point(2.6, 2.4, 9), dmg(3.8, 5, "minecraft:magic"), eapply(4.0, "poison", 8, 2), eapply(4.0, "slowness", 5, 1)]
            fx = [dust(w, r=1.8, h=0.8, v=1.2, count=45), "particle minecraft:item_slime ~ ~0.8 ~ 1.6 0.8 1.6 0.05 30"]
        elif slot == 2:  # 碧磷毒雾：前向滞留毒云
            body = [dmg_point(5, 4.2, 5, "minecraft:magic"), aec(5.5, 4.2, 8, [("poison", 2, 8), ("slowness", 1, 8), ("weakness", 0, 8)], 5.5),
                    eapply(9.0, "poison", 4, 1)]
            fx = [dust(w, r=3.0, h=0.6, v=0.8, count=70), "particle minecraft:item_slime ~ ~0.8 ~ 3.0 0.7 3.0 0.05 55"]
        elif slot == 3:  # 蛇皇威慑：范围恐惧削弱，自身疾行
            body = [dmg(8.0, 8, "minecraft:magic"), eapply(8.0, "weakness", 10, 2), eapply(8.0, "slowness", 7, 3),
                    eapply(8.0, "poison", 6, 1), papply("@s", "speed", 10, 1), papply("@s", "resistance", 10, 1)]
            fx = circle_dust(w, 5.0, 8, 0.3, 26) + [dust(w, r=4.2, h=1.0, v=1.4, count=75), elem(w, 4.2, 1.0, 1.2, 45, 0.08)]
        else:  # 碧磷蛇皇真身：大范围复合毒域
            body = [dmg(9.0, 20, "minecraft:magic"), eapply(9.0, "poison", 12, 3), eapply(9.0, "wither", 8, 1),
                    eapply(9.0, "slowness", 9, 2), aec(3, 4.8, 8, [("poison", 2, 3), ("slowness", 1, 3)], 3.5),
                    papply("@s", "resistance", 12, 1), papply("@s", "regeneration", 10, 1)]
            fx = circle_dust(w, 5.6, 10, 0.35, 30) + [dust(w, r=5.0, h=1.0, v=1.8, count=100), elem(w, 5.2, 1.2, 1.8, 85, 0.09)]

    # ================================================================ 9 幽冥灵猫
    elif wid == 9:
        if slot == 1:  # 幽冥突刺：瞬步穿刺 + 破甲
            body = [dash(6), dmg(4.2, 11, "minecraft:player_attack"), eapply(4.2, "weakness", 5, 1), eapply(4.2, "slowness", 4, 1), papply("@s", "speed", 6, 1)]
            fx = [dust(w, r=1.6, h=0.9, v=1.0, count=45), "particle minecraft:sweep_attack ~ ~1 ~ 1.6 0.7 1.6 0 3", "particle minecraft:smoke ~ ~0.8 ~ 1.2 1 1.2 0.04 24"]
        elif slot == 2:  # 幽冥百爪：五连爪击（独立多段）
            body = [dmg(3.8, 4, "minecraft:player_attack"), dmg(3.8, 4, "minecraft:mob_attack"), dmg(4.2, 4, "minecraft:magic"),
                    dmg(4.2, 4, "minecraft:player_attack"), dmg(4.8, 4, "minecraft:magic"), papply("@s", "speed", 8, 2)]
            fx = [dust(w, r=2.0, h=1.0, v=1.2, count=45), dust(w, r=2.6, h=1.0, v=1.2, count=55),
                  "particle minecraft:sweep_attack ~ ~1 ~ 2.4 0.8 2.4 0 4", "particle minecraft:crit ~ ~1 ~ 2 0.8 2 0.2 30"]
        elif slot == 3:  # 幽冥裂空斩：远距突进斩 + 致盲
            body = [dash(8), dmg_point(1.5, 4.2, 15), eapply(5.5, "wither", 4, 0), eapply(5.5, "blindness", 4, 0), eapply(5.5, "slowness", 4, 1)]
            fx = line_fx(w, 9, 1.2, 8) + [dust(w, r=3.0, h=1.0, v=1.5, count=65), "particle minecraft:sweep_attack ~ ~1 ~ 3.4 0.9 3.4 0 6"]
        else:  # 幽冥灵猫真身：隐匿狂攻 + 群体暗影撕裂
            body = [papply("@s", "invisibility", 5, 0), papply("@s", "speed", 14, 3), papply("@s", "jump_boost", 12, 2),
                    papply("@s", "absorption", 10, 2), dmg(7.5, 22, "minecraft:player_attack"), dmg(4.5, 8, "minecraft:magic"),
                    eapply(7.5, "weakness", 8, 1), eapply(7.5, "blindness", 5, 0)]
            fx = circle_dust(w, 4.8, 10, 0.3, 28) + [dust(w, r=4.8, h=1.2, v=1.8, count=95), "particle minecraft:sweep_attack ~ ~1 ~ 5 1.1 5 0 10", "particle minecraft:smoke ~ ~1 ~ 4 1.5 4 0.08 60"]

    # ================================================================ 10 奇茸通天菊
    elif wid == 10:
        if slot == 1:  # 奇茸飞针：三段飞针，越远越痛
            body = [dmg_point(3, 1.4, 6), dmg_point(6, 1.6, 7), dmg_point(10, 2.2, 9), eapply(10, "slowness", 4, 1)]
            fx = line_fx(w, 11, 1.1, 7) + ["particle minecraft:end_rod ~ ~1.2 ~ 1.5 1.2 1.5 0.08 24"]
        elif slot == 2:  # 通天护体：金菊护盾 + 回血
            body = [papply("@s", "absorption", 13, 3), papply("@s", "resistance", 13, 2), papply("@s", "regeneration", 8, 1),
                    "effect clear @s minecraft:poison", "effect clear @s minecraft:wither"]
            fx = [dust(w, r=1.8, h=1.0, v=1.2, count=50), "particle minecraft:heart ~ ~1 ~ 1 1 1 0.05 12", "particle minecraft:end_rod ~ ~1 ~ 1.2 1.2 1.2 0.06 20"]
        elif slot == 3:  # 金蕊花阵：范围友方增益 + 敌方削韧
            body = team_buff(8, [("strength", 10, 1), ("speed", 10, 1), ("regeneration", 8, 1)]) + [
                dmg(7.5, 9, "minecraft:magic"), eapply(7.5, "slowness", 6, 2), eapply(7.5, "weakness", 6, 1)]
            fx = [dust(w, r=3.8, h=0.9, v=1.0, count=80)] + circle_dust(w, 4.8, 8, 0.25, 26) + [elem(w, 3.6, 1.0, 1.2, 35, 0.06)]
        else:  # 奇茸通天菊真身：花海庇护 + 金蕊审判
            body = team_buff(9, [("instant_health", 1, 2), ("absorption", 14, 3), ("strength", 12, 1), ("speed", 12, 1), ("regeneration", 10, 2)]) + [
                dmg(8.5, 18, "minecraft:magic"), eapply(8.5, "slowness", 8, 2), eapply(8.5, "weakness", 8, 1)]
            fx = [dust(w, r=4.8, h=1.2, v=1.3, count=105), "particle minecraft:end_rod ~ ~1 ~ 4 1.6 4 0.12 55"] + circle_dust(w, 6.0, 10, 0.3, 32)

    # ================================================================ 11 死亡蛛皇
    elif wid == 11:
        if slot == 1:  # 蛛丝束缚：中距拉拽 + 强禁锢
            body = [dmg(7.5, 6, "minecraft:magic"), eapply(7.5, "slowness", 8, 5), eapply(7.5, "poison", 5, 1), eapply(7.5, "weakness", 5, 1)] + pull(7.5, 0.9, 2)
            fx = line_fx(w, 8, 1.4, 7) + [dust(w, r=3.4, h=0.5, v=0.8, count=55), "particle minecraft:item_slime ~ ~0.8 ~ 2.6 0.5 2.6 0.03 20"]
        elif slot == 2:  # 死亡毒刺：贯穿毒刺 + 剧毒
            body = [dmg_point(5, 1.5, 9, "minecraft:magic"), dmg_point(11, 2.3, 13, "minecraft:magic"),
                    eapply(11, "poison", 10, 3), eapply(11, "slowness", 6, 2)]
            fx = line_fx(w, 12, 1.1, 10) + [dust(w, r=1.6, h=1.0, v=1.3, count=45), elem(w, 1.8, 1.0, 1.2, 35, 0.07)]
        elif slot == 3:  # 死亡领域：腐蚀领域，削弱 + 毒
            body = [dmg(8.0, 11, "minecraft:magic"), eapply(8.0, "poison", 10, 3), eapply(8.0, "slowness", 8, 3),
                    eapply(8.0, "weakness", 8, 2), aec(1, 4.2, 7, [("poison", 1, 2), ("slowness", 1, 2)], 5.0),
                    papply("@s", "absorption", 12, 2), papply("@s", "resistance", 10, 1)]
            fx = circle_dust(w, 4.8, 10, 0.3, 28) + [dust(w, r=4.4, h=0.9, v=1.2, count=80), "particle minecraft:item_slime ~ ~1 ~ 4 0.9 4 0.05 45"]
        else:  # 死亡蛛皇真身：死亡天幕，多控一体
            body = [dmg(9.0, 20, "minecraft:magic"), eapply(10.0, "poison", 12, 4), eapply(10.0, "wither", 8, 2),
                    eapply(10.0, "slowness", 10, 4), eapply(10.0, "blindness", 5, 0), eapply(10.0, "weakness", 8, 2),
                    papply("@s", "absorption", 12, 3), papply("@s", "resistance", 12, 1)]
            fx = circle_dust(w, 5.8, 12, 0.35, 30) + [dust(w, r=5.2, h=1.1, v=1.6, count=105), "particle minecraft:item_slime ~ ~1 ~ 5 1.2 5 0.06 60"]

    # ================================================================ 12 鬼魅
    elif wid == 12:
        if slot == 1:  # 鬼影爪：近身穿魂 + 致盲
            body = [dmg_point(2.6, 2.6, 10, "minecraft:magic"), eapply(4.0, "blindness", 5, 0), eapply(4.0, "weakness", 5, 1)]
            fx = [dust(w, r=1.8, h=1.0, v=1.1, count=45), "particle minecraft:smoke ~ ~1 ~ 1.6 0.9 1.6 0.04 28", "particle minecraft:soul_fire_flame ~ ~1 ~ 1.4 0.9 1.4 0.04 20"]
        elif slot == 2:  # 魅影迷踪：隐匿疾行 + 残影惊吓
            body = [papply("@s", "invisibility", 8, 0), papply("@s", "speed", 12, 2), papply("@s", "slow_falling", 10, 0),
                    eapply(4.5, "weakness", 6, 1), eapply(4.5, "blindness", 4, 0), dash(4)]
            fx = [dust(w, r=1.5, h=1.0, v=1.2, count=40), "particle minecraft:smoke ~ ~1 ~ 1.2 1.0 1.2 0.06 35"]
        elif slot == 3:  # 怨灵冲击：穿透式精神冲击 + 恐惧浮空
            body = [dmg_point(4, 2.2, 8, "minecraft:magic"), dmg_point(9, 2.8, 12, "minecraft:magic"),
                    eapply(9, "blindness", 6, 0), eapply(9, "wither", 4, 1), eapply(9, "levitation", 2, 1)]
            fx = line_fx(w, 10, 1.4, 8) + [dust(w, r=2.8, h=1.0, v=1.4, count=60), "particle minecraft:soul_fire_flame ~ ~1 ~ 2.4 1.0 2.4 0.06 35"]
        else:  # 鬼魅真身：怨灵降临，全员恐惧
            body = [papply("@s", "invisibility", 4, 0), papply("@s", "speed", 12, 2), papply("@s", "resistance", 12, 1),
                    dmg(8.5, 20, "minecraft:magic"), eapply(8.5, "blindness", 8, 0), eapply(8.5, "wither", 8, 2),
                    eapply(8.5, "weakness", 8, 2), eapply(8.5, "levitation", 2, 0)]
            fx = circle_dust(w, 5.0, 10, 0.3, 28) + [dust(w, r=4.8, h=1.2, v=1.6, count=95), "particle minecraft:soul_fire_flame ~ ~1 ~ 4.4 1.2 4.4 0.07 55", "particle minecraft:smoke ~ ~1 ~ 4 1.4 4 0.08 55"]

    # ================================================================ 13 七宝琉璃塔
    elif wid == 13:
        if slot == 1:  # 力量增幅
            body = team_buff(10, [("strength", 14, 2)])
            fx = [dust(w, r=3.4, h=1.0, v=0.8, count=65), "particle minecraft:end_rod ~ ~1 ~ 2.4 1.0 2.4 0.08 28", "particle minecraft:totem_of_undying ~ ~1 ~ 2 1 2 0.06 15"]
        elif slot == 2:  # 速度增幅
            body = team_buff(10, [("speed", 14, 3), ("jump_boost", 14, 2)])
            fx = [dust(w, r=3.4, h=0.8, v=0.8, count=65), "particle minecraft:cloud ~ ~0.4 ~ 2.4 0.3 2.4 0.04 20", "particle minecraft:end_rod ~ ~0.6 ~ 2.2 0.5 2.2 0.1 24"]
        elif slot == 3:  # 防御增幅
            body = team_buff(10, [("resistance", 14, 2), ("absorption", 14, 3)])
            fx = [dust(w, r=3.4, h=1.0, v=1.0, count=70), "particle minecraft:totem_of_undying ~ ~1 ~ 2.4 1.1 2.4 0.1 24"] + circle_dust(w, 4.2, 6, 0.25, 20)
        else:  # 七宝琉璃真身：全队四重增幅
            body = team_buff(12, [("strength", 16, 2), ("speed", 16, 2), ("resistance", 16, 2), ("absorption", 16, 4), ("regeneration", 14, 2)])
            fx = [dust(w, r=4.8, h=1.2, v=1.1, count=105), "particle minecraft:totem_of_undying ~ ~1 ~ 4 1.4 4 0.12 55"] + circle_dust(w, 6.2, 10, 0.3, 32)

    # ================================================================ 14 九心海棠
    elif wid == 14:
        if slot == 1:  # 海棠花雨：中范围治疗
            body = team_buff(9, [("instant_health", 1, 1), ("regeneration", 7, 1)])
            fx = [dust(w, r=3.4, h=1.0, v=0.9, count=70), "particle minecraft:heart ~ ~1 ~ 2.6 1.2 2.6 0.04 32"]
        elif slot == 2:  # 九心回春：强力单体/团队大治疗
            body = team_buff(8, [("instant_health", 1, 3), ("health_boost", 10, 2), ("regeneration", 8, 2)])
            fx = [dust(w, r=2.6, h=0.9, v=1.0, count=60), "particle minecraft:heart ~ ~1 ~ 2 1 2 0.05 28", "particle minecraft:happy_villager ~ ~1 ~ 2 1 2 0.05 20"]
        elif slot == 3:  # 海棠净化：全体净化 + 护盾
            body = cleanse_team(10) + team_buff(10, [("absorption", 12, 3), ("speed", 10, 1), ("regeneration", 8, 1)])
            fx = [dust(w, r=3.8, h=1.0, v=1.0, count=75), "particle minecraft:end_rod ~ ~1 ~ 3 1.2 3 0.1 30", "particle minecraft:heart ~ ~1 ~ 2.8 1.2 2.8 0.04 20"]
        else:  # 九心海棠真身：大范围守护复苏（无伤害纯辅助）
            body = cleanse_team(11) + team_buff(11, [("instant_health", 1, 2), ("regeneration", 12, 2), ("resistance", 12, 2), ("absorption", 14, 4), ("health_boost", 12, 3)])
            fx = [dust(w, r=4.8, h=1.2, v=1.1, count=105), "particle minecraft:heart ~ ~1 ~ 4 1.4 4 0.08 55", "particle minecraft:totem_of_undying ~ ~1 ~ 3.6 1.4 3.6 0.1 36"] + circle_dust(w, 6.2, 10, 0.3, 30)

    # ================================================================ 15 香肠
    elif wid == 15:
        if slot == 1:  # 恢复大香肠
            body = team_buff(8, [("instant_health", 1, 1), ("saturation", 1, 2)])
            fx = [dust(w, r=2.8, h=0.9, v=0.8, count=55), "particle minecraft:heart ~ ~1 ~ 2 1 2 0.05 24"]
        elif slot == 2:  # 解毒大香肠
            body = cleanse_team(9, True, ["poison", "wither", "nausea", "hunger", "weakness"]) + team_buff(9, [("regeneration", 8, 1), ("saturation", 1, 1)])
            fx = [dust(w, r=3.0, h=0.9, v=0.8, count=60), "particle minecraft:happy_villager ~ ~1 ~ 2.2 1 2.2 0.05 24"]
        elif slot == 3:  # 亢奋大香肠
            body = team_buff(9, [("strength", 12, 2), ("speed", 12, 2), ("jump_boost", 12, 2), ("absorption", 12, 1)])
            fx = [dust(w, r=3.0, h=1.0, v=1.0, count=65), "particle minecraft:flame ~ ~1 ~ 2.2 1.0 2.2 0.04 28", "particle minecraft:crit ~ ~1 ~ 2.4 1.1 2.4 0.1 20"]
        else:  # 极品香肠盛宴：全队大补给
            body = cleanse_team(10) + team_buff(10, [("instant_health", 1, 3), ("saturation", 1, 4), ("regeneration", 12, 2), ("absorption", 12, 3), ("strength", 12, 2), ("speed", 12, 1), ("resistance", 12, 1)])
            fx = [dust(w, r=4.6, h=1.2, v=1.0, count=95), "particle minecraft:heart ~ ~1 ~ 3.8 1.2 3.8 0.06 50", "particle minecraft:happy_villager ~ ~1 ~ 3.4 1.2 3.4 0.07 38"] + circle_dust(w, 6.0, 8, 0.3, 28)

    # ================================================================ 16 柔骨兔
    elif wid == 16:
        if slot == 1:  # 腰弓：后空翻踢击 + 挑飞
            body = ["tp @s ^ ^1.2 ^-3.0", dmg_point(3.8, 3.2, 10), dmg(4.4, 4, "minecraft:player_attack"), eapply(4.4, "slowness", 5, 1)] + launch(4.4, 1.0)
            fx = [dust(w, r=2.0, h=0.8, v=1.2, count=45), "particle minecraft:cloud ~ ~0.3 ~ 1.8 0.2 1.8 0.04 24", "particle minecraft:sweep_attack ~ ~1.2 ~ 2 0.8 2 0 3"]
        elif slot == 2:  # 魅惑：无伤害强控 + 显形
            body = [eapply(8.0, "slowness", 7, 3), eapply(8.0, "weakness", 7, 1), eapply(8.0, "glowing", 10, 0),
                    papply("@s", "speed", 8, 1)]
            fx = [dust(w, r=3.6, h=1.0, v=0.8, count=65), "particle minecraft:heart ~ ~1 ~ 2.6 1.1 2.6 0.04 32", "particle minecraft:happy_villager ~ ~1 ~ 2.6 1.1 2.6 0.05 22"]
        elif slot == 3:  # 八段摔：连续四段摔击 + 击飞
            body = [dash(2), dmg(3.8, 4, "minecraft:player_attack"), dmg(4.0, 4, "minecraft:mob_attack"),
                    dmg(4.2, 4, "minecraft:magic"), dmg(4.4, 4, "minecraft:player_attack"),
                    eapply(4.4, "slowness", 6, 2)] + launch(4.4, 1.8)
            fx = [dust(w, r=2.2, h=0.8, v=1.2, count=45), dust(w, r=2.8, h=0.9, v=1.3, count=55),
                  "particle minecraft:sweep_attack ~ ~1 ~ 2.6 0.8 2.6 0 4", "particle minecraft:cloud ~ ~0.4 ~ 2.2 0.3 2.2 0.04 22"]
        else:  # 柔骨真身：极限机动 + 瞬步群体击飞
            body = [papply("@s", "speed", 14, 3), papply("@s", "jump_boost", 14, 3), papply("@s", "slow_falling", 12, 0),
                    papply("@s", "absorption", 12, 2), dash(5), dmg(6.5, 19, "minecraft:player_attack"), dmg(4.5, 6, "minecraft:magic"),
                    eapply(6.5, "slowness", 8, 2)] + launch(5.5, 1.8)
            fx = line_fx(w, 7, 1.4, 7) + circle_dust(w, 4.8, 8, 0.3, 26) + [dust(w, r=4.6, h=1.0, v=1.6, count=90), "particle minecraft:cloud ~ ~0.4 ~ 4 0.5 4 0.06 55"]

    # 组装：带 damage / pull 的魂技需要在最前加 caster 标签、末尾移除
    need_caster = any("run damage" in ln or "facing entity @p[tag=dl_caster]" in ln for ln in body) or any("run damage" in ln for ln in fx)
    if need_caster:
        lines.insert(0, "tag @s add dl_caster")
    lines += body + fx
    if need_caster:
        lines.append("tag @s remove dl_caster")
    return lines