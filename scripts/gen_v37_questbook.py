# -*- coding: utf-8 -*-
"""v37：新增海神九考 FTB 任务书章节，并补写杀戮之都杀神领域与魂兽生态分层。"""
import json
from pathlib import Path

CH = Path(__file__).resolve().parent.parent / "ftbquests" / "quests" / "chapters"


def q(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


def quest(qid, title, icon, x, y, shape, deps, desc, tasks, rewards=None):
    parts = [
        f'id: "{qid}"',
        f"title: {q(title)}",
        f"icon: {q(icon)}",
        f"x: {float(x):.1f}d",
        f"y: {float(y):.1f}d",
        f"shape: {q(shape)}",
        "size: 1.0d",
    ]
    if deps:
        parts.append("dependencies: [" + ", ".join(q(d) for d in deps) + "]")
    parts.append("description: [" + ", ".join(q(d) for d in desc) + "]")
    parts.append("tasks: [" + tasks + "]")
    if rewards:
        parts.append("rewards: [" + rewards + "]")
    return "{\n" + "".join(f"\t\t\t{p},\n" for p in parts) + "\t\t}"


def adv_task(tid, advancement):
    return f'{{ id: "{tid}", type: "advancement", advancement: {q(advancement)}, criterion: "" }}'


def biome_task(tid, biome):
    return f'{{ id: "{tid}", type: "biome", biome: {q(biome)} }}'


def check_task(tid):
    return f'{{ id: "{tid}", type: "checkmark" }}'


def xp_reward(rid, xp):
    return f'{{ id: "{rid}", type: "xp", xp: {int(xp)}, auto: "disabled" }}'


# ---------------- 1) 新章节：神位传承 · 海神九考 ----------------
seagod_quests = []
prev = None
P = "20000000000A"

# (qnum_hex, title, icon, y, task, desc, xp)
definition = [
    ("0001", "接受海神九考", "minecraft:heart_of_the_sea", 0,
     adv_task("5000000000000140", "douluo:gameplay/seagod/start"),
     [
         "海神九考是海神神位的传承试炼，需魂力达到 70 级。",
         "前往海神岛·海神殿（-3850, 118, 229，主世界）找大祭司波塞西；可输入 /function douluo:tp/haishen_dian 直达。",
         "点击聊天栏「接受 · 开启海神九考」，系统会生成独立维度「海神领域」并传送你进入第一考。",
         "左上角任务指引 HUD 会常驻显示当前该做什么、地点、坐标、距离与方向（按 K 可隐藏/显示）。",
     ], 100),
    ("0002", "踏入海神领域", "minecraft:prismarine_bricks", 2,
     biome_task("5000000000000142", "douluo:seagod_realm"),
     [
         "海神领域是海神九考专属的独立试炼维度（超平坦、禁止破坏方块）。",
         "开启九考后自动进入；中途离开可回海神殿找波塞西，点击「进入海神领域 · 继续当前考核」。",
         "九考顺序：海神之光 → 环形封锁 → 潮汐炼体 → 巅峰鲨鲸之战 → 七圣柱守护者 → 坚持一炷香 → 拔海神三叉戟 → 九环·全魂骨·复活陪伴者 → 七情考验与神位传承。",
         "每通过一考都会提升海神亲和力并发放金魂币/魂环结晶/魂骨碎片；九考圆满时亲和力为 115%。",
     ], 200),
    ("0003", "第1考 · 海神之光", "minecraft:lantern", 4,
     adv_task("5000000000000144", "douluo:gameplay/seagod/trial_1"),
     [
         "地点：海神领域·重压天梯（起点约 -32,-20,18；顶端平台 5,13,18）。",
         "顶着双倍重力威压，沿石阶登上顶端平台即可通过。",
         "奖励：海神亲和力 +5%，以及金魂币、魂环结晶等资源。",
     ], 300),
    ("0004", "第2考 · 环形封锁", "minecraft:prismarine_crystals", 6,
     adv_task("5000000000000146", "douluo:gameplay/seagod/trial_2"),
     [
         "地点：海神领域·环形水道（起点 -62,-19,3；终点平台 -30,-19,3）。",
         "穿越环形海抵达终点平台；途中不可伤害魔魂大白鲨（十万年海魂兽）。",
         "奖励：海神亲和力 +5% 与资源，通关后进入第三考。",
     ], 300),
    ("0005", "第3考 · 潮汐炼体", "minecraft:nautilus_shell", 8,
     adv_task("5000000000000148", "douluo:gameplay/seagod/trial_3"),
     [
         "地点：海神领域·沉银柱（0,-19,-36）。",
         "站上沉银柱平台，在潮汐冲刷下累计坚持 60 秒；离开平台范围计时会归零。",
         "奖励：海神亲和力 +15% 与资源。",
     ], 400),
    ("0006", "第4考 · 巅峰鲨鲸之战", "minecraft:diamond_sword", 10,
     adv_task("500000000000014A", "douluo:gameplay/seagod/trial_4"),
     [
         "地点：海神领域·鲨鲸战场（36,-19,-4 附近）。",
         "协助魔魂大白鲨群，击败邪魔虎鲸王幻影（6000 血）。",
         "奖励：海神亲和力 +10% 与资源。",
     ], 500),
    ("0007", "第5考 · 七圣柱守护者", "minecraft:beacon", 12,
     adv_task("500000000000014C", "douluo:gameplay/seagod/trial_5"),
     [
         "地点：海神领域·七圣柱广场（0,-20,-11 附近）。",
         "从第一考起依次挑战并击败七位圣柱守护者；每战胜一位，下一考会自动将你传送到对应圣柱前。",
         "奖励：海神亲和力 +15% 与资源。",
     ], 600),
    ("0008", "第6考 · 坚持一炷香", "minecraft:clock", 14,
     adv_task("500000000000014E", "douluo:gameplay/seagod/trial_6"),
     [
         "地点：海神领域·一炷香高台（-36,-19,-24 附近）。",
         "在波塞西投影的攻击下坚持 60 秒（一炷香）；不必战胜她，活下来即可通过。",
         "奖励：海神亲和力 +20% 与资源。",
     ], 700),
    ("0009", "第7考 · 拔出海神三叉戟", "minecraft:trident", 16,
     adv_task("5000000000000150", "douluo:gameplay/seagod/trial_7"),
     [
         "地点：海神领域·中央祭坛（0,-20,7 附近）。",
         "靠近海神祭坛，点击聊天栏按钮「拔出海神三叉戟」；获得神器认可即通过。",
         "奖励：海神亲和力 +15% 与资源。",
     ], 800),
    ("000A", "第8考 · 九环·全魂骨·复活陪伴者", "minecraft:rabbit_foot", 18,
     adv_task("5000000000000152", "douluo:gameplay/seagod/trial_8"),
     [
         "地点：海神领域·第八考水池（入口码头 0,-19,48；深海魔鲸王幻影在 0,-19,36 附近）。",
         "前置条件：九环圆满（9 个魂环）且至少融合 1 块魂骨；不足时先补魂环（核心区可猎万年魂环），并用 5 枚魂骨碎片右键锻造魂骨。",
         "达标后前往水池码头，击败深海魔鲸王·神考幻影（8000 血），复活小舞。",
         "奖励：海神亲和力 +30% 与资源。",
     ], 1200),
    ("000B", "第9考 · 七情考验与海神神位", "minecraft:nether_star", 20,
     adv_task("5000000000000154", "douluo:gameplay/seagod/trial_9"),
     [
         "地点：海神领域·七情祭坛（0,-20,7 附近）。",
         "进入第九考后点击聊天栏按钮，依次直面喜、怒、哀、惧、爱、恶、欲七情幻境（共 7 步）。",
         "渡过七情、重塑海神之心——正式继承海神神位！",
         "圆满奖励：海神之心、海神神装四件（头冠/胸铠/腿甲/战靴）、全部魂环年限 +50,000 年、永久海神祝福（水下呼吸/夜视/力量/抗性），以及 300 金魂币、20 魂环结晶、4 魂骨碎片。",
         "完成后可回海神岛与波塞西切磋；左上角指引会转向杀戮之都百胜 / 自由探索。",
     ], 3000),
]

for idx, (suffix, title, icon, y, task, desc, xp) in enumerate(definition):
    qid = P + suffix
    deps = [prev] if prev else []
    reward = xp_reward(f"5000000000000{0x141 + idx * 2:03X}", xp)
    seagod_quests.append(quest(qid, title, icon, 0, y, "hexagon" if idx in (0, 10) else "circle", deps, desc, task, reward))
    prev = qid

seagod_text = (
    "{\n"
    '\tid: "100000000000000B",\n'
    '\tgroup: "",\n'
    "\torder_index: 10,\n"
    '\tfilename: "douluo_seagod",\n'
    '\ttitle: "神位传承 · 海神九考",\n'
    '\ticon: "minecraft:heart_of_the_sea",\n'
    "\tquests: [\n"
    + ",\n".join("\t\t\t" + x for x in seagod_quests)
    + "\n\t],\n"
    "\tquest_links: []\n"
    "}\n"
)
(CH / "douluo_seagod.snbt").write_text(seagod_text, encoding="utf-8")
print("written douluo_seagod.snbt", len(seagod_quests), "quests")


# ---------------- 2) 补写 douluo_shalu.snbt：杀神领域奖励 ----------------
shalu_path = CH / "douluo_shalu.snbt"
shalu = shalu_path.read_text(encoding="utf-8")
old_line = '"百胜者夺得杀神称号，并开启与祭坛唐晨对话挑战的资格。"'
new_line = '"达成百胜即刻获得「杀神领域·初阶」：12 格内敌人虚弱 I + 缓慢，自身力量 I + 速度；同时开启挑战杀戮之王·唐晨的资格。"'
if new_line not in shalu:
    if old_line not in shalu:
        raise SystemExit("shalu hundred description not found")
    shalu = shalu.replace(old_line, new_line)

old_tang = '"唐晨只接受百胜者的挑战；胜利后自动返回祭坛并领取奖励。"'
new_tang = '"唐晨只接受百胜者的挑战；胜利后自动返回祭坛并领取奖励，同时「杀神领域」完全觉醒：范围扩至 16 格，自身力量提升至 II，领域内敌人虚弱 II + 缓慢。"'
if new_tang not in shalu:
    if old_tang not in shalu:
        raise SystemExit("shalu tang chen description not found")
    shalu = shalu.replace(old_tang, new_tang)

new_shalu_quest = quest(
    "2000000000050010",
    "杀神领域 · 完全觉醒",
    "minecraft:blaze_powder",
    -4, 8, "hexagon",
    ["2000000000050009"],
    [
        "击败杀戮之王·唐晨后自动触发：杀神领域完全觉醒。",
        "觉醒效果：领域范围由 12 格扩展至 16 格，自身力量提升至 II，领域内敌人虚弱 II + 缓慢。",
        "此强化永久生效；左上角任务指引会在百胜/觉醒阶段提示对应目标。",
    ],
    adv_task("5000000000000156", "douluo:gameplay/shalu/killing_domain_awaken"),
    xp_reward("5000000000000157", 800),
)
if "2000000000050010" not in shalu:
    marker = "\n\t],\n\tquest_links: []\n}\n"
    if not shalu.endswith(marker):
        raise SystemExit("shalu tail marker not found")
    shalu = shalu[: -len(marker)] + ",\n\t\t\t" + new_shalu_quest + marker
shalu_path.write_text(shalu, encoding="utf-8")
print("patched douluo_shalu.snbt")


# ---------------- 3) 补写 douluo_beast_codex.snbt：魂兽生态分层 ----------------
beast_path = CH / "douluo_beast_codex.snbt"
beast = beast_path.read_text(encoding="utf-8")
new_beast_quest = quest(
    "2000000000070005",
    "魂兽生态分层",
    "minecraft:spyglass",
    -4, 2, "hexagon",
    [],
    [
        "【野外】主世界自然野外：只生成低阶魂兽，魂环年份封顶 1,000 年（千年）；96 格内约 12 只，密度已大幅降低。",
        "【魂兽森林·外层】星斗大森林、猎魂森林、落日森林、皇家狩猎场外圈：同样只生成低阶魂兽，千年封顶；96 格内约 24 只。",
        "【魂兽森林·核心区】仅核心区才生成万年以上魂兽（年份 10,000~99,000 年）；96 格内约 30 只，包含高阶专属物种。",
        "核心区范围：星斗大森林中心湖周边半径 180 格（含中心湖群系）、猎魂森林中心 (-1252,-232) 半径 120 格、落日森林 (-520,-1686) 半径 120 格、皇家狩猎场 (1120,-1130) 半径 100 格。",
        "极北之地与各城池不自然生成魂兽；需要高年份魂环请深入核心区，低阶魂环在野外或森林外层即可获取。",
        "可在游戏内用 /douluo_beast zone 查看当前位置生态分区，用 /douluo_beast core 查看核心区判定。",
    ],
    check_task("5000000000000158"),
    xp_reward("5000000000000159", 100),
)
if "2000000000070005" not in beast:
    marker = "\n\t],\n\tquest_links: []\n}\n"
    if not beast.endswith(marker):
        raise SystemExit("beast codex tail marker not found")
    beast = beast[: -len(marker)] + ",\n\t\t\t" + new_beast_quest + marker
beast_path.write_text(beast, encoding="utf-8")
print("patched douluo_beast_codex.snbt")