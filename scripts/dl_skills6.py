# -*- coding: utf-8 -*-
"""v29：16 武魂 × 第 5~10 魂技（共 96 个）——原著已给出的按原著命名与设定，原著未给出的原创补全。

每个魂技都有独立名称（dl_data.py）、独立机制、独立数值与粒子表现；
对应 3D 精模与专属演出由资源包 gen_ult_skills.py（CMD 8xxx）与模组 UltSkillFxManager 实现。
"""
import math

from dl_data import DIRECTIONS, WUHUN_BY_ID
from dl_skills import (EFF, ELEM_PARTICLE, aec, circle_dust, cleanse_team, dash, dmg, dmg_point,
                       dust, eapply, elem, launch, line_fx, papply, pull, team_buff)


def A(r, amount, dtype="minecraft:player_attack"):
    return dmg(r, amount, dtype)


def P(dist, r, amount, dtype="minecraft:player_attack"):
    return dmg_point(dist, r, amount, dtype)


def E(r, eff, sec, amp):
    return eapply(r, eff, sec, amp)


def buff(entries, r=10):
    return team_buff(r, entries)


def _default_fx(w, slot):
    r = 2.4 + (slot - 4) * 0.45
    lines = [dust(w, r=r, h=1.0 + (slot - 5) * 0.12, v=1.4 + (slot - 5) * 0.15,
                  count=50 + (slot - 5) * 9),
             elem(w, r * 0.9, 1.0, r * 0.5, 34 + (slot - 5) * 8, 0.09)]
    if slot >= 7:
        lines += circle_dust(w, r + 0.8, 8, 0.3, 24)
    if slot in (6, 8, 9, 10):
        lines += line_fx(w, 8 + slot * 0.7, 1.7, 8)
    return lines


def _body(wid, slot):
    """返回 (body_lines, fx_lines)。body 为机制行，fx 为额外粒子/表现行。"""
    body = []
    fx = []

    # ================================================================ 1 昊天锤
    if wid == 1:
        if slot == 5:    # 震地波：砸地冲击波，减速并掀退
            body = [A(7.5, 18), A(4.2, 10, "minecraft:mob_attack"), E(7.5, "slowness", 6, 2),
                    E(7.5, "weakness", 5, 1)] + launch(6.0, 0.8)
        elif slot == 6:  # 昊天九绝：九道锤劲层层递进
            body = [P(2.6, 2.2, 8), P(4.4, 2.4, 9), P(6.2, 2.6, 10), P(8.0, 2.8, 11), P(9.8, 3.0, 12),
                    E(8.0, "slowness", 7, 2), papply("@s", "strength", 10, 1)]
        elif slot == 7:  # 器魂真身·昊天真身：巨锤器魂加身，力量防御全面暴涨
            body = [papply("@s", "strength", 16, 3), papply("@s", "resistance", 16, 2),
                    papply("@s", "absorption", 16, 4), papply("@s", "speed", 14, 1),
                    A(8.5, 24), E(8.5, "slowness", 8, 3)] + launch(7.0, 1.4)
        elif slot == 8:  # 大须弥锤·碎星：蓄力一击打碎星斗
            body = [P(6.0, 4.2, 30), A(9.0, 16, "minecraft:mob_attack"), E(9.0, "slowness", 10, 3),
                    E(9.0, "weakness", 10, 2), papply("@s", "absorption", 12, 3)] + launch(8.0, 1.5)
        elif slot == 9:  # 昊天九绝·破天：九重锤劲贯穿前方
            body = [P(4.0, 3.2, 16), P(8.0, 3.6, 18), P(12.0, 4.0, 20), A(6.5, 12),
                    E(10.0, "slowness", 8, 3), E(10.0, "glowing", 10, 0), papply("@s", "strength", 12, 2)]
        else:            # 神技·一锤定乾坤：天地一锤，万法俱寂
            body = [A(14.0, 42), P(7.0, 5.0, 26), E(14.0, "slowness", 12, 4), E(14.0, "weakness", 10, 2),
                    E(14.0, "glowing", 12, 0), papply("@s", "strength", 18, 3), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4)] + launch(10.0, 2.0)

    # ================================================================ 2 蓝电霸王龙
    elif wid == 2:
        if slot == 5:    # 雷霆龙首：雷龙头首扑咬贯穿
            body = [P(5.0, 2.4, 14), P(10.5, 3.0, 18), E(10.5, "slowness", 5, 2), E(10.5, "glowing", 8, 0)]
        elif slot == 6:  # 雷龙吐息：贯穿雷息扫射
            body = [P(5.0, 1.8, 12), P(9.0, 2.2, 16), P(13.0, 2.6, 20), E(13.0, "weakness", 6, 1),
                    E(13.0, "slowness", 5, 2)]
        elif slot == 7:  # 雷翼风暴：雷翼展开旋风斩
            body = [dash(2), A(7.0, 22), E(7.0, "slowness", 6, 2), E(7.0, "weakness", 6, 1),
                    papply("@s", "strength", 12, 1), papply("@s", "speed", 12, 2)]
        elif slot == 8:  # 蓝电神雷劫：三段落雷天罚
            body = [P(5.0, 3.0, 18), P(9.0, 3.4, 22), P(13.0, 3.8, 26), E(13.0, "glowing", 10, 0),
                    E(13.0, "slowness", 6, 3), aec(6, 3.6, 4, [("glowing", 0, 4), ("slowness", 1, 4)], 6)]
        elif slot == 9:  # 雷龙灭世：雷龙真形封锁战场
            body = [A(10.0, 30), P(8.0, 4.5, 24), E(10.0, "slowness", 10, 3), E(10.0, "weakness", 8, 2),
                    E(10.0, "glowing", 12, 0), papply("@s", "resistance", 14, 2), papply("@s", "speed", 14, 2)]
        else:            # 神技·九天雷罚：九霄神雷尽落
            body = [A(12.0, 34), P(6.0, 4.0, 22), P(11.0, 4.2, 26), E(12.0, "slowness", 12, 4),
                    E(12.0, "weakness", 10, 3), E(12.0, "glowing", 14, 0), papply("@s", "strength", 18, 3),
                    papply("@s", "speed", 18, 3), papply("@s", "resistance", 18, 2), papply("@s", "absorption", 18, 3)] + launch(9.0, 1.2)

    # ================================================================ 3 邪火凤凰
    elif wid == 3:
        if slot == 5:    # 凤凰流星雨：火羽流星三轮坠落
            body = [P(4.0, 3.0, 9, "minecraft:on_fire"), P(7.0, 3.2, 10, "minecraft:on_fire"),
                    P(10.0, 3.4, 12, "minecraft:on_fire"), E(10.0, "slowness", 5, 2)]
        elif slot == 6:  # 凤凰穿云击：俯冲贯穿
            body = [dash(4), P(4.0, 2.6, 16, "minecraft:on_fire"), P(9.0, 2.8, 20, "minecraft:on_fire"),
                    E(9.0, "slowness", 5, 1), E(9.0, "glowing", 6, 0)]
        elif slot == 7:  # 凤翼天翔：凤翼展空，凌空压制
            body = [papply("@s", "slow_falling", 14, 0), papply("@s", "speed", 14, 2),
                    papply("@s", "strength", 12, 2), papply("@s", "absorption", 12, 2),
                    A(6.5, 20), A(6.5, 8, "minecraft:on_fire"), E(6.5, "slowness", 6, 2)]
        elif slot == 8:  # 十首火凤凰：十首齐鸣，烈焰焚原
            body = [A(9.5, 28), P(8.0, 4.0, 20, "minecraft:in_fire"), E(9.5, "slowness", 8, 3),
                    E(9.5, "weakness", 6, 1), papply("@s", "fire_resistance", 16, 0)]
        elif slot == 9:  # 凤凰领域：邪火领域，灼烧并持续削弱
            body = [aec(4, 4.8, 6, [("slowness", 2, 6), ("weakness", 1, 6)], 4), A(9.5, 26, "minecraft:on_fire"),
                    A(9.5, 12), E(9.5, "slowness", 8, 3), papply("@s", "regeneration", 12, 2),
                    papply("@s", "speed", 12, 2)]
        else:            # 神技·浴火涅槃·焚天：涅槃真火焚尽天穹
            body = [A(14.0, 38, "minecraft:on_fire"), P(8.0, 5.0, 26, "minecraft:in_fire"),
                    E(14.0, "slowness", 12, 4), E(14.0, "weakness", 10, 2), E(14.0, "glowing", 12, 0),
                    papply("@s", "regeneration", 18, 3), papply("@s", "absorption", 18, 4),
                    papply("@s", "resistance", 18, 2), papply("@s", "fire_resistance", 20, 0),
                    papply("@s", "strength", 18, 3)]

    # ================================================================ 4 白虎
    elif wid == 4:
        if slot == 5:    # 白虎魔神变：魔神之躯
            body = [papply("@s", "strength", 16, 3), papply("@s", "speed", 16, 2),
                    papply("@s", "resistance", 16, 2), papply("@s", "absorption", 16, 3),
                    A(7.5, 24), E(7.5, "slowness", 5, 2)]
        elif slot == 6:  # 白虎破灭杀：破灭三爪
            body = [dash(3), P(4.0, 3.0, 18), P(8.0, 3.4, 22), E(8.0, "slowness", 6, 2),
                    E(8.0, "weakness", 6, 1)]
        elif slot == 7:  # 白虎真身：白虎真身碾压
            body = [papply("@s", "strength", 16, 4), papply("@s", "resistance", 16, 3),
                    papply("@s", "speed", 14, 2), papply("@s", "absorption", 16, 4),
                    A(8.5, 26), E(8.5, "slowness", 8, 3)] + launch(7.0, 1.2)
        elif slot == 8:  # 白虎领域：虎威领域压制
            body = [aec(3, 4.6, 6, [("weakness", 1, 6), ("slowness", 2, 6)], 4), A(9.0, 24),
                    A(5.0, 10, "minecraft:mob_attack"), E(9.0, "weakness", 8, 2),
                    papply("@s", "strength", 12, 2)]
        elif slot == 9:  # 白虎裂天啸：虎啸裂天，震慑群敌
            body = [A(10.0, 30), E(10.0, "weakness", 10, 2), E(10.0, "slowness", 8, 3),
                    E(10.0, "glowing", 10, 0), papply("@s", "resistance", 12, 2)] + launch(8.0, 1.0)
        else:            # 神技·白虎镇天吼：百兽之王镇天怒吼
            body = [A(14.0, 44), P(7.0, 5.0, 28), E(14.0, "slowness", 12, 4), E(14.0, "weakness", 10, 3),
                    E(14.0, "blindness", 4, 0), E(14.0, "glowing", 12, 0),
                    papply("@s", "strength", 18, 3), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4), papply("@s", "speed", 18, 2)] + launch(10.0, 1.6)

    # ================================================================ 5 七杀剑
    elif wid == 5:
        if slot == 5:    # 威震四方：四向剑气齐斩
            body = [A(7.0, 20), P(6.0, 3.2, 16), P(11.0, 3.6, 18), E(11.0, "slowness", 5, 2)]
        elif slot == 6:  # 万剑归宗：万剑齐发
            body = [A(11.0, 20), P(8.0, 5.0, 24), P(14.0, 4.0, 16), E(11.0, "slowness", 8, 3),
                    E(11.0, "weakness", 6, 1)]
        elif slot == 7:  # 七杀真身：人随剑走
            body = [papply("@s", "strength", 16, 3), papply("@s", "speed", 14, 2),
                    papply("@s", "resistance", 14, 2), papply("@s", "absorption", 14, 3),
                    dash(3), A(9.0, 28), E(9.0, "slowness", 7, 2)]
        elif slot == 8:  # 移山填海：剑气压境
            body = [P(6.0, 4.0, 24), P(11.0, 4.6, 28), P(16.0, 4.2, 22),
                    E(11.0, "slowness", 8, 2), E(11.0, "weakness", 6, 1)]
        elif slot == 9:  # 神魔两斩：一斩神，一斩魔
            body = [A(10.5, 28), P(9.0, 4.0, 30), E(10.5, "wither", 6, 1), E(10.5, "slowness", 8, 3),
                    papply("@s", "strength", 12, 2)]
        else:            # 神技·人剑合一·七杀领域
            body = [A(15.0, 20), P(5.0, 4.0, 26), P(10.0, 5.2, 34),
                    aec(5, 4.6, 6, [("slowness", 2, 6), ("weakness", 1, 6)], 5),
                    E(12.0, "slowness", 10, 4), papply("@s", "strength", 18, 4),
                    papply("@s", "speed", 18, 3), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4)] + launch(8.0, 1.4)

    # ================================================================ 6 六翼天使
    elif wid == 6:
        if slot == 5:    # 神圣之剑：圣剑贯穿
            body = [P(5.0, 2.6, 16), P(11.0, 3.2, 20), E(11.0, "glowing", 10, 0),
                    E(11.0, "slowness", 5, 2)]
        elif slot == 6:  # 天使咆哮：圣音震魂
            body = [A(8.5, 22), E(8.5, "weakness", 8, 2), E(8.5, "slowness", 6, 2),
                    E(8.5, "glowing", 10, 0), papply("@s", "resistance", 12, 1)]
        elif slot == 7:  # 天使虚像：六翼虚像分身掠阵
            body = [A(8.0, 18), E(8.0, "glowing", 10, 0), E(8.0, "slowness", 6, 2),
                    papply("@s", "speed", 14, 3), papply("@s", "strength", 14, 2),
                    papply("@s", "resistance", 14, 2), papply("@s", "absorption", 12, 2)]
        elif slot == 8:  # 天使领域：圣光领域
            body = [aec(4, 4.8, 6, [("glowing", 0, 6), ("slowness", 2, 6)], 4), A(9.5, 24),
                    E(9.5, "glowing", 10, 0), E(9.5, "weakness", 8, 2),
                    buff([("regeneration", 10, 2), ("absorption", 12, 3)], 10)]
        elif slot == 9:  # 六翼审判：六翼齐张，圣裁降临
            body = [A(11.0, 28), P(8.0, 4.2, 24), E(11.0, "slowness", 10, 3),
                    E(11.0, "weakness", 8, 2), E(11.0, "glowing", 12, 0), papply("@s", "strength", 14, 2)]
        else:            # 神技·天使神装·圣裁
            body = [A(15.0, 42), P(9.0, 5.2, 30), E(15.0, "slowness", 12, 4),
                    E(15.0, "weakness", 10, 3), E(15.0, "glowing", 14, 0), E(15.0, "blindness", 4, 0),
                    papply("@s", "strength", 18, 3), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4), papply("@s", "regeneration", 18, 3),
                    papply("@s", "speed", 18, 2)]

    # ================================================================ 7 蓝银皇
    elif wid == 7:
        if slot == 5:    # 蓝银突刺阵：藤蔓突刺掀飞
            body = [P(4.0, 3.0, 16), P(8.0, 3.4, 18), E(8.0, "slowness", 8, 3)] + launch(7.0, 1.0)
        elif slot == 6:  # 蓝银邪魔镜之灭：镜面反噬
            body = [P(6.0, 3.2, 20), A(8.0, 12), E(8.0, "weakness", 8, 2),
                    E(8.0, "slowness", 8, 2), papply("@s", "absorption", 10, 2)]
        elif slot == 7:  # 蓝银虎鲸魔之摄：吞噬牵引
            body = [pull(9.0, 1.6, 3), A(9.0, 18), E(9.0, "slowness", 10, 4),
                    E(9.0, "weakness", 6, 1), papply("@s", "resistance", 10, 2)]
        elif slot == 8:  # 蓝银天青龙之魂：青龙之魂加身
            body = [P(5.0, 3.2, 16), P(10.0, 3.8, 22), A(8.5, 18),
                    E(10.0, "slowness", 8, 3), E(10.0, "weakness", 6, 1)]
        elif slot == 9:  # 蓝银青龙缠之韧：青龙缠绕万敌
            body = [A(10.0, 20), E(10.0, "slowness", 12, 5), E(10.0, "weakness", 10, 2),
                    E(10.0, "wither", 5, 1), papply("@s", "resistance", 14, 3),
                    papply("@s", "regeneration", 12, 2)] + pull(10.0, 1.0, 2)
        else:            # 神技·蓝银领域·森罗万象
            body = [aec(4, 5.5, 8, [("slowness", 3, 8), ("weakness", 1, 8), ("poison", 1, 8)], 4),
                    A(13.0, 36), A(13.0, 12), E(13.0, "slowness", 12, 4),
                    papply("@s", "absorption", 18, 4), papply("@s", "resistance", 18, 3),
                    papply("@s", "regeneration", 18, 3),
                    buff([("regeneration", 10, 2), ("resistance", 10, 1)], 9)]

    # ================================================================ 8 碧磷蛇皇
    elif wid == 8:
        if slot == 5:    # 蛇蟒天罡盾：碧磷护盾反噬近敌
            body = [papply("@s", "absorption", 16, 4), papply("@s", "resistance", 16, 3),
                    papply("@s", "regeneration", 12, 2), A(5.5, 10), E(6.5, "poison", 8, 2),
                    E(6.5, "slowness", 6, 2)]
        elif slot == 6:  # 碧磷迷阵：毒雾迷阵
            body = [aec(4, 4.8, 6, [("nausea", 1, 6), ("blindness", 0, 4), ("poison", 2, 6), ("slowness", 2, 6)], 4),
                    A(8.0, 14), E(9.0, "poison", 10, 3)]
        elif slot == 7:  # 碧磷紫毒·蛇皇毒潮
            body = [A(8.5, 20), E(8.5, "poison", 12, 4), E(8.5, "wither", 6, 1),
                    E(8.5, "slowness", 8, 3), aec(4, 4.2, 5, [("poison", 3, 5), ("slowness", 1, 5)], 4)]
        elif slot == 8:  # 时光凝固：毒皇领域冻结时光
            body = [E(9.5, "slowness", 10, 6), E(9.5, "weakness", 8, 2), E(9.5, "glowing", 10, 0),
                    E(9.5, "poison", 12, 3), A(9.0, 18), papply("@s", "speed", 10, 2)]
        elif slot == 9:  # 碧磷神光：贯穿毒光
            body = [P(4.0, 3.2, 18), P(9.0, 4.0, 22), P(14.0, 4.4, 26),
                    E(14.0, "poison", 12, 4), E(14.0, "wither", 8, 2), E(14.0, "slowness", 8, 3)]
        else:            # 神技·毒雾领域·万毒归墟
            body = [aec(4, 5.5, 8, [("poison", 4, 8), ("wither", 2, 8), ("slowness", 3, 8), ("weakness", 2, 8)], 4),
                    A(13.0, 30), E(13.0, "poison", 14, 5), E(13.0, "wither", 10, 3),
                    E(13.0, "slowness", 10, 4), papply("@s", "absorption", 18, 4),
                    papply("@s", "resistance", 18, 3), papply("@s", "regeneration", 18, 2)]

    # ================================================================ 9 幽冥灵猫
    elif wid == 9:
        if slot == 5:    # 幽冥影分身：疾影分身
            body = [dash(4), papply("@s", "speed", 14, 3), papply("@s", "strength", 12, 2),
                    A(6.0, 22), E(6.0, "slowness", 5, 2)]
        elif slot == 6:  # 幽冥影相连：影影相连三连斩
            body = [papply("@s", "speed", 12, 2), A(7.5, 12), A(7.5, 12), A(7.5, 12),
                    E(7.5, "blindness", 5, 0), E(7.5, "slowness", 6, 3)]
        elif slot == 7:  # 幽冥附体：灵猫附体
            body = [papply("@s", "strength", 14, 3), papply("@s", "speed", 14, 4),
                    papply("@s", "jump_boost", 14, 3), papply("@s", "absorption", 12, 3),
                    A(7.5, 24), E(7.5, "slowness", 6, 2)]
        elif slot == 8:  # 幽冥千影·鬼步：连闪重创
            body = [dash(7), A(8.5, 14), P(7.0, 3.6, 20), E(8.5, "blindness", 6, 0),
                    E(8.5, "slowness", 8, 3), papply("@s", "speed", 12, 3)]
        elif slot == 9:  # 幽冥九命绝杀：九命连绝
            body = [A(8.5, 16), A(9.0, 16), A(9.5, 18), E(9.5, "slowness", 10, 4),
                    E(9.5, "wither", 5, 1)] + launch(7.0, 1.0)
        else:            # 神技·幽冥白虎·裂空
            body = [A(14.0, 40), P(8.0, 5.0, 28), E(14.0, "slowness", 12, 4),
                    E(14.0, "weakness", 8, 2), E(14.0, "blindness", 5, 0),
                    papply("@s", "strength", 18, 3), papply("@s", "speed", 18, 4),
                    papply("@s", "absorption", 18, 4), papply("@s", "resistance", 18, 2)]

    # ================================================================ 10 奇茸通天菊
    elif wid == 10:
        if slot == 5:    # 寒英之聚：寒英凝结绽放
            body = [P(5.0, 3.0, 16), P(10.0, 3.4, 20), E(10.0, "slowness", 6, 3),
                    E(10.0, "weakness", 6, 1), papply("@s", "strength", 12, 2)]
        elif slot == 6:  # 金蕊泛流霞：金蕊流霞漫天
            body = [A(8.5, 20), E(8.5, "slowness", 8, 3), E(8.5, "glowing", 10, 0),
                    aec(3, 4.2, 5, [("slowness", 1, 5)], 3)]
        elif slot == 7:  # 流光万丈：金菊流光通天
            body = [P(4.0, 3.0, 18), P(9.0, 4.0, 22), P(14.0, 4.4, 26), E(14.0, "glowing", 10, 0),
                    E(14.0, "weakness", 8, 2), papply("@s", "resistance", 12, 2)]
        elif slot == 8:  # 菊花残满地伤：花残剑殇
            body = [A(10.5, 26), A(10.5, 12), E(10.5, "weakness", 10, 2),
                    E(10.5, "slowness", 10, 3), E(10.5, "wither", 6, 1)]
        elif slot == 9:  # 两极静止领域：静止领域
            body = [aec(4, 5.2, 6, [("slowness", 5, 6), ("weakness", 2, 6), ("glowing", 0, 6)], 4),
                    A(11.0, 24), E(11.0, "slowness", 10, 5), papply("@s", "speed", 12, 2),
                    papply("@s", "strength", 12, 2)]
        else:            # 神技·万华天裁
            body = [A(14.0, 42), P(9.0, 5.2, 30), E(14.0, "slowness", 12, 4),
                    E(14.0, "weakness", 10, 3), E(14.0, "glowing", 14, 0),
                    papply("@s", "strength", 18, 3), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4), papply("@s", "regeneration", 18, 2)]

    # ================================================================ 11 死亡蛛皇
    elif wid == 11:
        if slot == 5:    # 死亡毒雾：剧毒领域弥漫
            body = [aec(4, 4.8, 6, [("poison", 3, 6), ("wither", 1, 6), ("slowness", 2, 6)], 4),
                    A(8.5, 16), E(9.0, "poison", 12, 4)]
        elif slot == 6:  # 死亡猎杀：突进猎杀
            body = [dash(4), P(4.0, 3.0, 20), A(8.0, 22), E(8.0, "poison", 10, 3),
                    E(8.0, "slowness", 6, 2)]
        elif slot == 7:  # 嗜血蛛刺：吸血蛛刺
            body = [P(4.0, 3.0, 18), P(9.0, 3.4, 24), E(9.0, "wither", 6, 2),
                    E(9.0, "poison", 12, 4), papply("@s", "regeneration", 8, 3)]
        elif slot == 8:  # 蛛皇分身：分身连击
            body = [A(9.0, 14), A(9.5, 14), A(10.0, 16), E(10.0, "poison", 12, 4),
                    E(10.0, "slowness", 8, 3), papply("@s", "speed", 12, 2)]
        elif slot == 9:  # 不死之身：不死之躯
            body = [papply("@s", "resistance", 14, 4), papply("@s", "absorption", 16, 5),
                    papply("@s", "regeneration", 14, 4), papply("@s", "fire_resistance", 16, 0),
                    A(9.5, 20), E(9.5, "poison", 12, 4), E(9.5, "wither", 8, 2)]
        else:            # 神技·罗刹魔镰·修罗审判
            body = [A(14.0, 44), P(8.0, 5.2, 30), E(14.0, "poison", 14, 5),
                    E(14.0, "wither", 10, 3), E(14.0, "slowness", 12, 4),
                    E(14.0, "blindness", 5, 0), papply("@s", "strength", 18, 3),
                    papply("@s", "resistance", 18, 3), papply("@s", "absorption", 18, 4),
                    papply("@s", "regeneration", 18, 3)]

    # ================================================================ 12 鬼魅
    elif wid == 12:
        if slot == 5:    # 巨变鬼手：巨手擒拿
            body = [pull(8.0, 1.3, 2), A(7.5, 24), E(8.0, "slowness", 8, 3),
                    E(8.0, "weakness", 6, 2), E(8.0, "blindness", 4, 0)]
        elif slot == 6:  # 鬼门关：鬼门洞开
            body = [P(5.0, 3.2, 18), P(10.0, 3.8, 24), E(10.0, "wither", 6, 2),
                    E(10.0, "slowness", 8, 3), E(10.0, "blindness", 5, 0)]
        elif slot == 7:  # 黑影地潭手：地潭鬼手拖拽
            body = [aec(4, 4.6, 6, [("slowness", 4, 6), ("weakness", 1, 6)], 4), A(9.0, 20),
                    E(9.0, "slowness", 10, 4)] + pull(9.0, 1.2, 2)
        elif slot == 8:  # 魑魅魍魉：四鬼齐出
            body = [papply("@s", "invisibility", 4, 0), papply("@s", "speed", 12, 2),
                    A(8.5, 12), A(9.0, 12), A(9.5, 14), E(9.5, "blindness", 6, 0),
                    E(9.5, "wither", 6, 2), E(9.5, "weakness", 8, 2)]
        elif slot == 9:  # 地狱魍魉：地狱恶鬼降临
            body = [A(10.5, 32), E(10.5, "wither", 10, 3), E(10.5, "slowness", 10, 4),
                    E(10.5, "blindness", 6, 0)] + pull(10.0, 1.0, 2)
        else:            # 神技·黑狱鬼甲·万鬼朝宗
            body = [A(14.0, 42), P(9.0, 5.2, 28), E(14.0, "wither", 12, 4),
                    E(14.0, "slowness", 12, 4), E(14.0, "blindness", 6, 0),
                    E(14.0, "weakness", 10, 2), papply("@s", "resistance", 18, 3),
                    papply("@s", "absorption", 18, 4), papply("@s", "strength", 18, 3),
                    papply("@s", "speed", 18, 3)]

    # ================================================================ 13 七宝琉璃塔
    elif wid == 13:
        if slot == 5:    # 攻击增幅·五曰攻
            body = buff([("strength", 16, 3)], 12)
        elif slot == 6:  # 属性增幅·六曰增
            body = buff([("strength", 16, 2), ("speed", 16, 2), ("resistance", 16, 2), ("regeneration", 16, 2)], 12)
        elif slot == 7:  # 九宝真身
            body = buff([("strength", 18, 3), ("speed", 18, 3), ("resistance", 18, 3),
                         ("absorption", 18, 4), ("regeneration", 18, 3)], 14)
        elif slot == 8:  # 九宝神光护体
            body = cleanse_team(12) + buff([("resistance", 18, 4), ("absorption", 18, 5),
                                            ("fire_resistance", 18, 0)], 12)
        elif slot == 9:  # 九宝无敌神光
            body = cleanse_team(12) + buff([("resistance", 16, 5), ("absorption", 16, 6),
                                            ("regeneration", 16, 4), ("strength", 16, 3), ("speed", 16, 3)], 12)
        else:            # 神技·七宝领域·七宝神辉
            body = cleanse_team(16) + buff([("strength", 20, 4), ("speed", 20, 4), ("resistance", 20, 4),
                                            ("absorption", 20, 6), ("regeneration", 20, 4),
                                            ("health_boost", 20, 4), ("fire_resistance", 20, 0)], 16) + [
                A(9.0, 16, "minecraft:magic"), E(9.0, "glowing", 10, 0), E(9.0, "slowness", 6, 2)]

    # ================================================================ 14 九心海棠
    elif wid == 14:
        if slot == 5:    # 海棠守护
            body = cleanse_team(11) + buff([("absorption", 14, 4), ("resistance", 14, 2),
                                            ("regeneration", 12, 2)], 11)
        elif slot == 6:  # 镜花水月：幻境反噬
            body = buff([("invisibility", 8, 0), ("speed", 10, 2), ("regeneration", 10, 2),
                         ("resistance", 10, 1)], 10) + [
                A(6.5, 14, "minecraft:magic"), E(6.5, "slowness", 8, 3), E(6.5, "weakness", 8, 1),
                E(6.5, "glowing", 10, 0)]
        elif slot == 7:  # 落英缤纷·花雨葬
            body = [A(8.5, 20, "minecraft:magic"), P(8.0, 3.6, 18, "minecraft:magic"),
                    E(8.5, "slowness", 8, 3), E(8.5, "weakness", 8, 2)] + buff([("regeneration", 10, 2)], 10)
        elif slot == 8:  # 九心轮回·涅槃花海
            body = cleanse_team(12) + buff([("instant_health", 1, 3), ("regeneration", 14, 3),
                                            ("health_boost", 14, 3), ("absorption", 14, 4),
                                            ("resistance", 14, 2)], 12) + [
                A(9.0, 16, "minecraft:magic"), E(9.0, "slowness", 8, 3)]
        elif slot == 9:  # 九心领域·万花朝圣
            body = cleanse_team(14) + buff([("instant_health", 1, 4), ("regeneration", 16, 4),
                                            ("resistance", 16, 4), ("absorption", 16, 5),
                                            ("speed", 14, 2)], 14) + [
                A(10.0, 22, "minecraft:magic"), E(10.0, "slowness", 10, 4), E(10.0, "weakness", 8, 2)]
        else:            # 神技·九心海棠·长生渡
            body = cleanse_team(16) + buff([("instant_health", 1, 5), ("regeneration", 20, 5),
                                            ("resistance", 20, 5), ("absorption", 20, 7),
                                            ("health_boost", 20, 5), ("strength", 16, 2),
                                            ("speed", 16, 2)], 16) + [
                A(11.0, 24, "minecraft:magic"), E(11.0, "slowness", 12, 4),
                E(11.0, "weakness", 10, 3), E(11.0, "glowing", 12, 0)]

    # ================================================================ 15 香肠
    elif wid == 15:
        if slot == 5:    # 急速飞行蘑菇肠
            body = buff([("slow_falling", 20, 0), ("speed", 18, 3), ("jump_boost", 18, 3)], 10)
        elif slot == 6:  # 超越极限墨绿肠
            body = cleanse_team(10) + buff([("strength", 16, 3), ("speed", 16, 3),
                                            ("absorption", 16, 4), ("regeneration", 12, 2)], 10)
        elif slot == 7:  # 复制镜像肠
            body = buff([("strength", 16, 3), ("resistance", 16, 3), ("speed", 16, 2),
                         ("absorption", 16, 4), ("regeneration", 14, 2)], 12) + [
                A(8.0, 16, "minecraft:magic"), E(8.0, "glowing", 10, 0)]
        elif slot == 8:  # 坚挺金苍蝇
            body = cleanse_team(12) + buff([("resistance", 18, 4), ("absorption", 18, 5),
                                            ("regeneration", 18, 4), ("health_boost", 18, 4)], 12)
        elif slot == 9:  # 多一半钻石肠
            body = cleanse_team(12) + buff([("resistance", 18, 5), ("absorption", 18, 6),
                                            ("regeneration", 18, 4), ("strength", 18, 3),
                                            ("speed", 18, 3), ("health_boost", 18, 5)], 12) + [
                A(9.0, 18, "minecraft:magic"), E(9.0, "slowness", 8, 3)]
        else:            # 神技·食神盛宴·水晶毛虫肠
            body = cleanse_team(16) + buff([("instant_health", 1, 4), ("regeneration", 20, 5),
                                            ("resistance", 20, 5), ("absorption", 20, 7),
                                            ("strength", 20, 4), ("speed", 20, 4),
                                            ("health_boost", 20, 5), ("fire_resistance", 20, 0)], 16) + [
                A(10.0, 24, "minecraft:magic"), E(10.0, "slowness", 10, 4), E(10.0, "weakness", 8, 2)]

    # ================================================================ 16 柔骨兔
    elif wid == 16:
        if slot == 5:    # 瞬移
            body = [dash(7), papply("@s", "speed", 12, 3), papply("@s", "slow_falling", 10, 0),
                    A(6.5, 20), E(6.5, "slowness", 5, 2)]
        elif slot == 6:  # 无敌金身
            body = [papply("@s", "resistance", 10, 4), papply("@s", "absorption", 12, 4),
                    papply("@s", "regeneration", 10, 2), A(6.5, 16), E(6.5, "slowness", 6, 2)] + launch(5.5, 1.0)
        elif slot == 7:  # 柔骨锁：贴身锁技
            body = [pull(7.0, 1.2, 1), P(3.0, 2.8, 20), A(5.5, 12), E(5.5, "slowness", 10, 5),
                    E(5.5, "weakness", 8, 2)]
        elif slot == 8:  # 虚无·爆杀八段摔
            body = [dash(3), A(4.5, 9), A(5.0, 9), A(5.5, 10), A(6.0, 11),
                    E(6.0, "slowness", 8, 3)] + launch(6.0, 1.8, 2)
        elif slot == 9:  # 九天之月
            body = [A(7.0, 16), P(8.0, 4.0, 26), E(9.0, "slowness", 10, 4),
                    E(9.0, "weakness", 8, 2), E(9.0, "glowing", 10, 0),
                    papply("@s", "slow_falling", 12, 0), papply("@s", "jump_boost", 12, 3)]
        else:            # 神技·金丝魔网·月华天牢
            body = [A(12.0, 36), P(8.0, 5.0, 26), E(12.0, "slowness", 14, 6),
                    E(12.0, "weakness", 10, 3), E(12.0, "glowing", 12, 0),
                    papply("@s", "strength", 18, 3), papply("@s", "speed", 18, 4),
                    papply("@s", "absorption", 18, 4), papply("@s", "resistance", 18, 3)] + pull(10.0, 1.0, 2) + launch(8.0, 1.4)

    return body, fx


def _flatten(items):
    out = []
    for it in items:
        if isinstance(it, (list, tuple)):
            out.extend(_flatten(it))
        elif it:
            out.append(it)
    return out


def OPS6(wid, slot):
    w = WUHUN_BY_ID[wid]
    name = w["skills"][slot - 1]
    col = DIRECTIONS[w["dir"]][1]
    el = w["sound"]
    lines = ['title @s actionbar {"text":"◆ ' + name + '","color":"' + col + '","bold":true}',
             f"playsound douluo:skill_{el} player @a ~ ~ ~ 1.15 1.0"]
    if slot == 10:
        lines.append("playsound douluo:true_body master @a ~ ~ ~ 0.75 1.1")
    elif slot in (7, 8, 9):
        lines.append("playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2")
    body, fx = _body(wid, slot)
    body = _flatten(body)
    fx = _flatten(list(fx) + _default_fx(w, slot))
    need_caster = any("run damage" in ln or "facing entity @p[tag=dl_caster]" in ln for ln in body + fx)
    if need_caster:
        lines.insert(0, "tag @s add dl_caster")
    lines += body + fx
    if need_caster:
        lines.append("tag @s remove dl_caster")
    return lines