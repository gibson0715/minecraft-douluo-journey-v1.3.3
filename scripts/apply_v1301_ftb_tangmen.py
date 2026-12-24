# -*- coding: utf-8 -*-
"""V1.3.0：FTB 任务书新增「第七章 · 唐门工坊」章节 + 5 个唐门剧情进阶（advancement，impossible 触发器，由数据包函数 grant）
- 章节文件：ftbquests/quests/chapters/douluo_tangmen.snbt
- 进阶文件：datapack/douluo_gameplay/data/douluo/advancements/gameplay/tangmen/{enter,quest,trial_win,garden_win,harvest}.json
运行：python apply_v1301_ftb_tangmen.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MC = os.path.join(HERE, "..")
QDIR = os.path.join(MC, "ftbquests", "quests", "chapters")
ADIR = os.path.join(MC, "datapack", "douluo_gameplay", "data", "douluo", "advancements", "gameplay", "tangmen")

ADV = ["enter", "quest", "trial_win", "garden_win", "harvest"]

CMD = lambda rid, fn: ('{ id: "%s", type: "command", command: "/function douluo:gameplay/%s", elevate_perms: true, silent: true, auto: "disabled" }' % (rid, fn))


def quest(qid, title, icon, y, deps, desc, task_adv, ftb_fn, exp, tid, rid_cmd, rid_xp, shape="circle"):
    dep = 'dependencies: ["%s"],\n\t\t\t' % deps if deps else ""
    desc_s = ", ".join('"%s"' % d for d in desc)
    return "\t\t\t{\n" \
           "\t\t\tid: \"%s\",\n\t\t\ttitle: \"%s\",\n\t\t\ticon: \"%s\",\n\t\t\tx: 0.0d,\n\t\t\ty: %.1fd,\n" \
           "\t\t\tshape: \"%s\",\n\t\t\tsize: 1.0d,\n\t\t\t%sdescription: [%s],\n" \
           "\t\t\ttasks: [{ id: \"%s\", type: \"advancement\", advancement: \"douluo:gameplay/tangmen/%s\", criterion: \"\" }],\n" \
           "\t\t\trewards: [%s, %s],\n\t\t}," % (
               qid, title, icon, y, shape, dep, desc_s, tid, task_adv,
               CMD(rid_cmd, ftb_fn),
               ('{ id: "%s", type: "command", command: "/function douluo:gameplay/train/qt_exp_%d", elevate_perms: true, silent: true, auto: "disabled" }' % (rid_xp, exp)),
           )


QUESTS = [
    # (quest_id, title, icon, y, deps, desc, adv, ftb_reward_fn, exp, task_id, reward_cmd_id, reward_xp_id)
    ("20000000000C0001", "唐门秘境", "minecraft:ender_pearl", 0.0, None,
     ["在天斗城工坊街找到铁匠协会会长楼高，接下「唐门工坊」委托，获得「唐门·秘境令」。",
      "手持秘境令右键即可进入唐门秘境（唐门遗址）；令牌可反复使用。",
      "奖励：金魂币 ×20 + 修为 60。"],
     "enter", "tangmen/ftb_enter", 60, "50000000000C0001", "50000000000C0002", "50000000000C0003"),
    ("20000000000C0002", "楼高的委托", "minecraft:written_book", 2.0, "20000000000C0001",
     ["与楼高对话并接下委托（接取后立即发放秘境令、药草与金魂币）。",
      "进入秘境后沿中轴主路直行，遗址北侧就是守碑人墨问。",
      "奖励：金魂币 ×30 + 修为 80。"],
     "quest", "tangmen/ftb_quest", 80, "50000000000C0004", "50000000000C0005", "50000000000C0006"),
    ("20000000000C0003", "唐门试炼 · 机关傀「墨问」", "minecraft:iron_sword", 4.0, "20000000000C0002",
     ["从遗址西侧通路前往唐门试炼场（东门进入），与守碑人确认后开始试炼。",
      "守关 Boss：机关傀「墨问」19500 血、技能伤害 ×1.3；建议魂宗（40 级）以上再挑战。",
      "战斗中禁止飞行；试炼场为 60 格高斗兽场式石墙围合。",
      "奖励：金魂币 ×50 + 魂环结晶 ×2 + 修为 400。"],
     "trial_win", "tangmen/ftb_trial", 400, "50000000000C0007", "50000000000C0008", "50000000000C0009"),
    ("20000000000C0004", "冰火两仪眼 · 冰火毒蛟", "minecraft:blaze_powder", 6.0, "20000000000C0003",
     ["过试炼后前往冰火两仪眼药园（西门进），与独孤博对话并挑战药园守护兽。",
      "守护兽：冰火毒蛟 24650 血、攻击 26.1、技能伤害 ×1.45；药园内战斗同样禁止飞行。",
      "胜利后药园开放，可每 10 分钟向独孤博采集一轮药草。",
      "奖励：金魂币 ×80 + 冰火灵液 ×1 + 修为 600。"],
     "garden_win", "tangmen/ftb_garden", 600, "50000000000C000A", "50000000000C000B", "50000000000C000C"),
    ("20000000000C0005", "药园采集与唐门工坊", "minecraft:sweet_berries", 8.0, "20000000000C0004",
     ["向独孤博点击「采集一轮药草」，获得普通药草、冰火灵液与金魂币。",
      "按 C 打开魂师面板 → 工坊：锻造魂骨匣、唐门暗器、秘籍与炼药；仙草首次炼化永久生效。",
      "奖励：普通药草 ×3 + 修为 100。"],
     "harvest", "tangmen/ftb_harvest", 100, "50000000000C000D", "50000000000C000E", "50000000000C000F"),
]


def main():
    os.makedirs(ADIR, exist_ok=True)
    for a in ADV:
        with open(os.path.join(ADIR, a + ".json"), "w", encoding="utf-8", newline="\n") as f:
            f.write('{"criteria": {"granted": {"trigger": "minecraft:impossible"}}}\n')

    qs = [quest(*q) for q in QUESTS]
    body = "{\n\tid: \"100000000000000C\",\n\tgroup: \"\",\n\torder_index: 11,\n\tfilename: \"douluo_tangmen\",\n" \
           "\ttitle: \"第七章 · 唐门工坊\",\n\ticon: \"minecraft:brewing_stand\",\n\tquests: [\n" + "\n".join(qs) + "\n\t],\n\tquest_links: []\n}\n"
    with open(os.path.join(QDIR, "douluo_tangmen.snbt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    # 校验所有 id 唯一性
    ids = {}
    for fn in os.listdir(QDIR):
        if fn.endswith(".snbt"):
            s = open(os.path.join(QDIR, fn), encoding="utf-8").read()
            import re
            for m in re.finditer(r'id: "([0-9A-F]+)"', s):
                ids.setdefault(m.group(1), []).append(fn)
    dup = {k: v for k, v in ids.items() if len(v) > 1}
    print("tangmen chapter written; quests:", len(QUESTS), "advancements:", len(ADV), "dup ids:", dup)


if __name__ == "__main__":
    main()