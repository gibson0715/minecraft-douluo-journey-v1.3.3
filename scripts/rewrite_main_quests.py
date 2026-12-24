# -*- coding: utf-8 -*-
"""重写第一章任务书：基础成长 + 连贯的《蚀魂暗线》15 阶段主线。"""
from pathlib import Path
import shutil

ROOT = Path(r"D:\Users\32088\桌面\mc")
CH = ROOT / "work_gameplay" / "ftbquests" / "quests" / "chapters" / "douluo_main.snbt"
BAK = ROOT / "work_gameplay" / "backup" / "ftbquests_20261223"
BAK.mkdir(parents=True, exist_ok=True)
if CH.exists():
    dst = BAK / CH.name
    if not dst.exists():
        shutil.copy2(CH, dst)

def q(qid, title, icon, x, y, deps, desc, task, rewards=None, shape="circle", size=1.0):
    lines = []
    lines.append("\t\t{")
    lines.append(f'\t\t\tid: "{qid}",')
    lines.append(f'\t\t\ttitle: "{title}",')
    lines.append(f'\t\t\ticon: "{icon}",')
    lines.append(f"\t\t\tx: {x:.1f}d,")
    lines.append(f"\t\t\ty: {y:.1f}d,")
    lines.append(f'\t\t\tshape: "{shape}",')
    lines.append(f"\t\t\tsize: {size:.1f}d,")
    if deps:
        lines.append("\t\t\tdependencies: [" + ", ".join(f'"{d}"' for d in deps) + "],")
    lines.append("\t\t\tdescription: [")
    for i, d in enumerate(desc):
        comma = "," if i < len(desc) - 1 else ""
        lines.append(f'\t\t\t\t"{d}"{comma}')
    lines.append("\t\t\t],")
    lines.append(f"\t\t\ttasks: [{task}],")
    if rewards:
        lines.append("\t\t\trewards: [" + ", ".join(rewards) + "],")
    lines.append("\t\t\t},")
    return "\n".join(lines)

def adv(path, taskid):
    return f'{{ id: "{taskid}", type: "advancement", advancement: "{path}", criterion: "" }}'

def rcmd(fn, rid):
    return (f'{{ id: "{rid}", type: "command", command: "/function douluo:gameplay/train/{fn}", '
            f'elevate_perms: true, silent: true, auto: "disabled" }}')

def biome(b, taskid):
    return f'{{ id: "{taskid}", type: "biome", biome: "{b}" }}'

quests = []

# ---------- 基础成长线（保留原 ID，老存档进度不丢） ----------
quests.append(q(
    "2000000000000001", "初入斗罗大陆", "minecraft:writable_book", 0, 0, [],
    [
        "你降生在圣魂村，这里是传说开始的地方。",
        "按 L 打开任务书；左侧金色节点是贯穿大陆的主线《蚀魂暗线》，每完成一个阶段会自动点亮。",
        "右侧是成长与探索任务：觉醒武魂、吸收魂环、提升魂力、走遍斗罗大陆。"
    ],
    adv("douluo:gameplay/first_join", "5000000000000001"),
    [rcmd("qt_exp_30", "5000000000000003")], "hexagon"))

quests.append(q(
    "2000000000000002", "武魂觉醒", "minecraft:nautilus_shell", 0, 2, ["2000000000000001"],
    [
        "右键使用「武魂觉醒石」，在聊天栏选择武魂方向：强攻 / 敏攻 / 控制 / 辅助 / 食物。",
        "选定方向后，会在该方向武魂池中随机觉醒你的本命武魂，并解锁专属魂技与武魂附体。"
    ],
    adv("douluo:gameplay/awakened", "5000000000000004"),
    [rcmd("qt_exp_40", "5000000000000006")]))

quests.append(q(
    "2000000000000003", "第一次盘膝冥想", "minecraft:iron_ingot", 0, 4, ["2000000000000002"],
    [
        "按 C 打开魂师面板点击「修炼」（或右键魂师徽章）积累修为；修为满后自动提升魂力等级。",
        "魂力等级决定基础属性、修炼效率与 Boss 挑战门槛。",
        "1~29 级、30~59 级、60~98 级的升级所需修为分段递增；击败史莱克学院唐三可习得玄天功，永久加快修炼速度。"
    ],
    adv("douluo:gameplay/meditate_first", "5000000000000007"),
    [rcmd("qt_exp_30", "5000000000000009")]))

quests.append(q(
    "2000000000000004", "魂士 → 魂师", "minecraft:experience_bottle", 0, 6, ["2000000000000003"],
    [
        "将修为修炼到 10 级，成为真正的魂师。",
        "10 级后等级上限锁死，必须吸收第一枚魂环才能继续提升；之后每 10 级都要吸收下一枚魂环。"
    ],
    adv("douluo:gameplay/level_10", "500000000000000A"),
    [rcmd("qt_exp_60", "500000000000000C")]))

quests.append(q(
    "2000000000000005", "第一魂环", "minecraft:paper", 0, 8, ["2000000000000004"],
    [
        "主世界野外、星斗大森林、猎魂森林与极北之地会自然出现魂兽，击败后掉落对应年份的魂环。",
        "三大森林分为三层：外层百年、中层千年、核心层万年以上；越深入越危险，也越容易遇到高年份魂兽。",
        "魂力达到 10 级后右键魂环吸收，解锁第一魂技；魂环不可越级吸收：前三环最高 9999 年，4~6 环最高 99999 年。"
    ],
    adv("douluo:gameplay/ring_1", "500000000000000D"),
    [rcmd("qt_exp_80", "500000000000000F")]))

quests.append(q(
    "2000000000000006", "武魂附体", "minecraft:amethyst_shard", 0, 10, ["2000000000000005"],
    [
        "按 G 释放武魂附体，武魂模型将浮现并强化自身；再按 G 收回。",
        "潜行 + 右键武魂印记可发动武魂真身（第四魂环解锁）。",
        "吸收第四魂环后等级上限提升到 50 级，40 级起解锁正常飞行。"
    ],
    adv("douluo:gameplay/possess", "5000000000000010"),
    [rcmd("qt_exp_50", "5000000000000012")]))

quests.append(q(
    "2000000000000007", "第一次魂技", "minecraft:paper", 0, 12, ["2000000000000005"],
    [
        "吸收第一魂环后自动解锁第一魂技（无需令牌）。",
        "按数字键 1 释放第一魂技；长按 R 会呼出魂技侧栏（覆盖任务指引），用鼠标滚轮选择后松开释放。",
        "魂技只在主世界野外可破坏地形；城镇、圣魂村、武魂城等区域建筑与 Boss 战场受保护。"
    ],
    adv("douluo:gameplay/skill_first", "5000000000000013"),
    [rcmd("qt_exp_60", "5000000000000015")]))

# ---------- 探索支线（保留原 ID） ----------
quests.append(q(
    "2000000000000008", "圣魂村的清晨", "minecraft:poppy", 4, 2, ["2000000000000001"],
    [
        "在圣魂村四处走走，熟悉出生点与风物。",
        "村口有信使·阿七，村长·老杰克会告诉你主线《蚀魂暗线》的开端；这里也是每次重生的固定出生点。"
    ],
    biome("douluo:shenghun_village", "5000000000000016"),
    [rcmd("qt_exp_20", "5000000000000018")]))

quests.append(q(
    "2000000000000009", "诺丁城", "minecraft:bookshelf", 4, 4, ["2000000000000008"],
    [
        "诺丁城是大陆南方的初等学院城，从圣魂村向南即可抵达。",
        "城中有守夜人·霍安，他认得血信上的暗鳞印记——去找他推进第二章。"
    ],
    biome("douluo:nuoding_city", "5000000000000019"),
    [rcmd("qt_exp_30", "500000000000001B")]))

quests.append(q(
    "200000000000000A", "前往索托城", "minecraft:compass", 4, 14, ["2000000000000006"],
    [
        "史莱克学院就在索托城南郊。",
        "带上你的魂环与魂技前往索托城；在史莱克学院可以找到门卫老周与史莱克七怪，开启后续挑战。"
    ],
    biome("douluo:suotuo_city", "500000000000001C"),
    [rcmd("qt_exp_60", "500000000000001E")]))

# ---------- 《蚀魂暗线》主线 15 阶段 ----------
story = [
    ("第一章 · 血信", "minecraft:paper", [
        "在圣魂村找村长·老杰克，或在杀戮之都入口小镇酒馆找酒馆老板·血玛丽，开启主线《蚀魂暗线》。",
        "第一章目标：到圣魂村村口找信使·阿七，接过染血密函。",
        "密函上浮现出诡异的暗鳞纹路，指向诺丁城。"
    ]),
    ("第二章 · 诺丁城的守夜人", "minecraft:clock", [
        "带着染血密函前往诺丁城，找守夜人·霍安。",
        "霍安会解读密函并交给你一份抄本：可交给史莱克学院门卫老周、寄往武魂城档案库沈墨，或留在自己手中。",
        "这个选择会被记录，并在后续章节与结局评价中产生影响。"
    ]),
    ("第二章 · 星湖异动", "minecraft:bowl", [
        "暗鳞名单上出现了星斗大森林的名字。前往星斗小镇，找采药姑娘·阿萝打听消息。",
        "阿萝说最近星斗湖夜里总有黑影出没，守林人石伯一直在盯着。"
    ]),
    ("第三章 · 守林人石伯", "minecraft:oak_sapling", [
        "前往星斗湖，找守林人·石伯。",
        "石伯认出密函上的印记来自「蚀魂」——一个正在暗中猎取魂兽与魂师的神秘组织。"
    ]),
    ("第三章 · 湖畔营地", "minecraft:iron_sword", [
        "石伯发现湖畔出现了一处蚀魂卫营地。",
        "清剿湖畔的 3 名蚀魂卫，切断他们在星斗大森林的据点。"
    ]),
    ("第三章 · 向石伯复命", "minecraft:emerald", [
        "清剿完湖畔营地后，回星斗湖向守林人·石伯复命。",
        "石伯从蚀魂卫身上找到了下一处线索：天斗城。"
    ]),
    ("第四章 · 天斗暗潮", "minecraft:shield", [
        "前往天斗城，找禁卫统领·秦岳。",
        "城里近来有人失踪，秦岳怀疑与武魂殿内部的某个秘密派系有关。"
    ]),
    ("第四章 · 药庐失窃", "minecraft:potion", [
        "前往七宝琉璃宗药庐，找侍女·青禾。",
        "药庐失窃的药材清单与蚀魂实验有关；你可以把证据交给天斗皇室秦岳、留给七宝琉璃宗，或当场焚毁。"
    ]),
    ("第五章 · 教皇殿的阴影", "minecraft:book", [
        "带着线索去武魂城，找档案官·沈墨。",
        "沈墨查到了教皇殿深处的旧档：蚀魂暗线与武魂殿某位高层有关。"
    ]),
    ("第五章 · 教皇殿老仆", "minecraft:black_dye", [
        "进入武魂城教皇殿，找扫地老仆·陈伯。",
        "陈伯守着教皇殿最隐秘的旧事；与他对话，弄清「蚀魂暗线」真正的目的。"
    ]),
    ("第六章 · 抉择之路", "minecraft:nether_star", [
        "真相已明，陈伯让你选择要走的道路：史莱克并肩、武魂殿内应、借杀戮之都、或独行。",
        "这个选择会决定终章的盟友与结局走向（结局①~④）。"
    ]),
    ("终章 · 猩红之核", "minecraft:blaze_powder", [
        "前往杀戮之都黑市，找密探·影七。",
        "影七查到蚀魂暗线的核心——蚀魂化身·夜溟，正准备在杀戮之都凝成「腥红之核」。"
    ]),
    ("终章 · 夜溟之战", "minecraft:netherite_sword", [
        "击败蚀魂化身·夜溟。",
        "夜溟藏身于杀戮之都深处，建议组队并准备好魂骨技与恢复手段；击败后即可终结蚀魂暗线。"
    ]),
    ("终章 · 魂核归属", "minecraft:amethyst_cluster", [
        "击败夜溟后，回杀戮之都黑市与密探·影七对话。",
        "腥红之核的最终归属将决定大陆的未来。"
    ]),
    ("尾声 · 破晓之后", "minecraft:beacon", [
        "《蚀魂暗线》主线完结：你的选择已经写下结局①破晓之盟 / ②武魂新序 / ③修罗新王 / ④自由之魂。",
        "主线结束后仍可继续自由探索：挑战十三位 Boss、完成海神九考等六大神位剧情、探索唐门秘境与三大森林。",
        "随时按 L 打开任务书查看其余章节；主线阶段会自动同步到本页。"
    ]),
]

prev = "2000000000000007"
for i, (title, icon, desc) in enumerate(story, start=1):
    qid = f"20000000000003{i:02d}"
    tid = f"50000000000003{i:02d}"
    deps = [prev]
    y = 14 + (i - 1) * 2
    # 第 1 阶段同时承接初入斗罗
    if i == 1:
        deps.append("2000000000000001")
    quests.append(q(qid, title, icon, -6, y, deps, desc,
                    adv(f"douluo:gameplay/story/s{i}", tid),
                    None, "hexagon" if i in (1, 11, 15) else "circle"))
    prev = qid

out = "{\n\tid: \"1000000000000001\",\n\tgroup: \"\",\n\torder_index: 0,\n"
out += "\tfilename: \"douluo_main\",\n\ttitle: \"第一章 · 初入斗罗\",\n\ticon: \"minecraft:writable_book\",\n\tquests: [\n"
out += "\n".join(quests) + "\n\t],\n\tquest_links: []\n}\n"
CH.write_text(out, encoding="utf-8")
print("wrote", CH, len(quests), "quests", CH.stat().st_size, "bytes")