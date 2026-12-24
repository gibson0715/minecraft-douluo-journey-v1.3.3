# -*- coding: utf-8 -*-
"""V1.3.0：更新游戏内玩法说明 / 作弊指令大全 / docs help_cheats.md（唐门、魂骨、修为经验化、战力平衡、竞技场禁飞）。"""
import json
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo" / "functions" / "gameplay"
MD = ROOT / "work_gameplay" / "docs" / "help_cheats.md"


def tellraw(obj):
    return "tellraw @s " + json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def text_line(text, color="white", bold=False):
    return tellraw({"text": text, "color": color, "bold": bold, "italic": False})


def btn(label, cmd, hover, color="gold", bold=True):
    return tellraw([{
        "text": label, "color": color, "bold": bold, "italic": False,
        "clickEvent": {"action": "run_command", "value": cmd},
        "hoverEvent": {"action": "show_text", "contents": {"text": hover, "italic": False}},
    }])


# ============================================================
# 1) help.mcfunction
# ============================================================
help_path = DP / "help.mcfunction"
help_src = help_path.read_text(encoding="utf-8")

old_over = "到上限后修为不再累积；"
new_over = "修为可无限累积：达到上限后溢出的修为保留，吸收下一魂环突破后自动使用；击杀生物、挖矿、熔炼等获得的原版经验按 1:1 转为魂师修为。"
if old_over in help_src:
    help_src = help_src.replace(old_over, new_over, 1)
assert new_over in help_src, "help ③ 溢出文案未更新"

# 去掉旧的 v130 块（可重复执行）
a = help_src.find("# v130_tangmen_help_begin")
b = help_src.find("# v130_tangmen_help_end")
if a != -1 and b != -1:
    help_src = help_src[:a] + help_src[b + len("# v130_tangmen_help_end"):].lstrip("\n")

blk = ["# v130_tangmen_help_begin"]
blk.append(text_line("===== V1.3.0 新增：唐门工坊 · 魂骨体系 · 修为经验化 · 战力平衡与竞技场 =====", "gold", True))
blk.append(text_line("㉔ 经验即修为：击杀生物、挖矿、熔炼等获得的原版经验按 1:1 转为魂师修为；击杀魂兽按「年份 × 0.01」结算（如 5000 年 = 50 修为，最低 1，封顶 500）；挑战 Boss 奖励 1000~5000 修为（按难度阶梯）；FTB 任务书奖励也统一转为修为。修为溢出保留，突破魂环后自动继续使用。", "white"))
blk.append(text_line("㉕ 唐门工坊支线：天斗城工坊街找铁匠协会会长·楼高（1345,72,-1673）接委托，用「唐门·秘境令」右键进入唐门秘境；在遗址正门找守碑人·墨问接受唐门试炼（机关傀·墨问 19500 血），通过后前往冰火两仪眼药园找毒斗罗·独孤博，击败药园守护兽·冰火毒蛟（24650 血）开放药园——药草每 10 分钟可采一轮（普通药草 ×5、冰火灵液 ×1、金魂币 ×15）。", "aqua"))
blk.append(text_line("㉖ 工坊与魂骨：按 C 打开魂师面板 →「工坊」可锻造 / 炼药（各 Lv.1~10，可双修）：锻造魂骨匣、唐门暗器（袖箭匣、诸葛神弩箭匣、暴雨梨花针、佛怒唐莲、秘境令）与绝学（玄玉手、控鹤擒龙），炼药（冰火灵液、疗伤药、魂力药剂、解毒剂、冰火玉露丸、九转还魂丹）；点击「魂骨」查看并吸收六部位魂骨（头 / 躯干 / 左右臂 / 左右腿 × 百年 / 千年 / 万年 / 十万年 × 九属性），右键魂骨匣抽取，右键魂骨吸收（高品质可替换低品质并返还旧骨），按 B 释放魂骨技。", "white"))
blk.append(text_line("㉗ V1.3.0 战力平衡：13 位 Boss 与全部魂兽按梯度整体加强（生命、攻击与技能倍率上调）；玩家每级成长与魂环 / 魂骨 / 仙草加成下调，40 级不再拥有三条血条；泰坦巨猿与天青牛蟒的挑战门槛提高到魂力 80 级（需先拥有十万年魂环实力再挑战）。", "yellow"))
blk.append(text_line("㉘ Boss 战场升级：全部 Boss 场地加建 60 格高的史诗竞技场式围墙（常规 Boss 战场为半径 75 格圆形斗兽场，唐门试炼场与药园为 60 格高环形石墙）；Boss 场地 / 维度内禁止飞行（40 级解锁的飞行暂封），战斗结束或离开后自动恢复。", "yellow"))
blk.append(btn("[打开唐门 · 魂骨 · 修为作弊指令]", "/function douluo:gameplay/help_cheats/tangmen", "唐门剧情一键解锁、双 Boss 跳过、工坊满级、魂骨满配 / 重置、修为直加与秘境传送", "gold"))
blk.append(btn("[打开作弊指令大全]", "/function douluo:gameplay/help_cheats", "按分类查看并一键执行全部作弊 / 快捷指令", "gold"))
blk.append("# v130_tangmen_help_end")
help_src = help_src.rstrip("\n") + "\n" + "\n".join(blk) + "\n"
help_path.write_text(help_src, encoding="utf-8", newline="\n")

# ============================================================
# 2) help_cheats.mcfunction（目录页新增 ⑫ 唐门按钮）
# ============================================================
dir_path = DP / "help_cheats.mcfunction"
dir_src = dir_path.read_text(encoding="utf-8")
a = dir_src.find("# v130_tangmen_help_begin")
b = dir_src.find("# v130_tangmen_help_end")
if a != -1 and b != -1:
    dir_src = dir_src[:a] + dir_src[b + len("# v130_tangmen_help_end"):].lstrip("\n")
dblk = [
    "# v130_tangmen_help_begin",
    btn("[⑫ 唐门工坊 · 魂骨 · 修为 · 秘境（V1.3.0）]", "/function douluo:gameplay/help_cheats/tangmen",
        "唐门剧情一键解锁、双 Boss 跳过、工坊满级、魂骨满配 / 重置、修为直加与秘境传送", "gold"),
    "# v130_tangmen_help_end",
]
dir_src = dir_src.rstrip("\n") + "\n" + "\n".join(dblk) + "\n"
dir_path.write_text(dir_src, encoding="utf-8", newline="\n")

# ============================================================
# 3) help_cheats/tangmen.mcfunction
# ============================================================
tg = ["# V1.3.0 唐门工坊 · 魂骨 · 修为 · 秘境 · 作弊指令页（由 update_help_v130.py 生成）"]
tg.append(text_line("===== 唐门工坊 · 魂骨体系 · 修为 · 秘境 · 作弊指令 =====", "gold", True))
tg.append(text_line("以下每条均可点击执行；唐门支线正常从楼高处接取委托开始，作弊可用于快速体验工坊、魂骨与秘境内容。", "gray"))
tg.append(btn("[一键解锁唐门工坊（阶段 5 + 绝学 / 仙草全满 + 材料）]", "/function douluo:gameplay/tangmen/cheat_unlock",
              "剧情直设阶段 5；紫极魔瞳 / 玄玉手 / 控鹤擒龙全学会、五色仙草图鉴全满；送秘境令 ×1、金魂币 500、魂环结晶 30、魂骨碎片 30、普通药草 20、冰火灵液 10、四种仙草各 1、绮罗郁金香多枚", "gold"))
tg.append(btn("[直接通过唐门试炼（击败守碑人墨问）]", "/function douluo:gameplay/tangmen/cheat_trial_win",
              "清除 19500 血的机关傀·墨问与模型，剧情阶段设为 3（可找守碑人前往药园）", "aqua"))
tg.append(btn("[直接通过药园守护兽（击败冰火毒蛟）]", "/function douluo:gameplay/tangmen/cheat_garden_win",
              "清除 24650 血的冰火毒蛟与模型，剧情阶段设为 5，药园开放（可向独孤博采药）", "aqua"))
tg.append(btn("[跳转到天斗城工坊街 · 楼高身旁]", "/execute in minecraft:overworld run tp @s 1346.5 72.0 -1677.5 0 0",
              "传送回天斗城工坊街（等同于「离开唐门秘境」）", "green"))
tg.append(btn("[传送到唐门秘境 · 遗址正门（入口）]", "/execute in douluo:tangmen_realm run tp @s 0.5 -16.0 26.5 180 0",
              "传送至唐门秘境遗址正门入口（守碑人墨问在 (0,-16,18)）", "green"))
tg.append(btn("[传送到冰火两仪眼药园 · 西门]", "/execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0",
              "传送至药园西门（独孤博在 (67,-16,56)）", "green"))
tg.append(btn("[传送到唐门试炼场 · 入口]", "/execute in douluo:tangmen_realm run tp @s -45.5 -16.0 -56.5 90 0",
              "仅传送，不生成 Boss；要开战请找守碑人对话或执行 start_trial（需剧情阶段 1 以上）", "green"))
tg.append(btn("[锻造与炼药升到 Lv.10（满级）]", "/function douluo:gameplay/tangmen/cheat_workshop_lv10",
              "dl_forge_lv 与 dl_alch_lv 设为 10、经验清零，全部 17 个配方解锁", "light_purple"))
tg.append(btn("[一键穿戴六部位满配十万年魂骨]", "/function douluo:gameplay/tangmen/cheat_bones_max",
              "头骨·精神 / 躯干骨·生命 / 左臂骨·力量 / 右臂骨·火 / 左腿骨·疾风 / 右腿骨·冰，全部十万年品质（q=4）", "light_purple"))
tg.append(btn("[清空全部魂骨（重置为未吸收）]", "/function douluo:gameplay/tangmen/cheat_bones_reset",
              "清零六部位魂骨品质与属性（dl_sb_q0..5 / dl_sb_a0..5），dl_bone=0；不返还旧骨与材料", "red"))
tg.append(btn("[修为 +100（魂师经验）]", "/function douluo:gameplay/train/qt_exp_100", "直接获得 100 点修为（原版经验 1:1 转化后的同一通道）", "aqua", False))
tg.append(btn("[修为 +500]", "/function douluo:gameplay/train/qt_exp_500", "直接获得 500 点修为", "aqua", False))
tg.append(btn("[修为 +1000]", "/function douluo:gameplay/train/qt_exp_1000", "直接获得 1000 点修为", "aqua", False))
tg.append(btn("[修为 +3000]", "/function douluo:gameplay/train/qt_exp_3000", "直接获得 3000 点修为", "aqua", False))
tg.append(text_line("提示：修为直加函数共 23 档（20/30/40/50/60/80/100/120/150/180/200/250/300/350/400/500/600/700/800/1000/1200/1500/3000），格式 /function douluo:gameplay/train/qt_exp_<N>；也可 /scoreboard players set #gain_award dl_tmp <N> 后执行 /function douluo:gameplay/train/gain_award。", "gray", False))
tg.append(btn("[返回作弊指令目录]", "/function douluo:gameplay/help_cheats", "返回作弊指令大全", "gold"))
tg.append(btn("[返回玩法说明]", "/function douluo:help", "打开魂师玩法说明", "gold"))
(DP / "help_cheats" / "tangmen.mcfunction").write_text("\n".join(tg) + "\n", encoding="utf-8", newline="\n")

# ============================================================
# 4) docs/help_cheats.md
# ============================================================
md = MD.read_text(encoding="utf-8")
md = md.replace("### ◆ 泰坦巨猿｜星斗大森林·中心湖｜需魂力 20 级｜", "### ◆ 泰坦巨猿｜星斗大森林·中心湖｜需魂力 80 级｜")
md = md.replace("### ◆ 天青牛蟒｜星斗大森林·中心湖｜需魂力 20 级｜", "### ◆ 天青牛蟒｜星斗大森林·中心湖｜需魂力 80 级｜")
marker = "## 作弊指令 · 唐门工坊 · 魂骨 · 修为 · 秘境（V1.3.0）"
if marker in md:
    md = md[:md.index(marker)].rstrip("\n") + "\n"

add = []
add.append("")
add.append(marker)
add.append("")
add.append("> 与游戏内「作弊指令大全 → ⑫ 唐门工坊 · 魂骨 · 修为 · 秘境（V1.3.0）」页面同步；每条均可在游戏内点击执行。正常玩法请到天斗城工坊街找铁匠协会会长·楼高（1345,72,-1673）接取委托。")
add.append("")
add.append("### 一、唐门剧情与双 Boss 跳过")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_unlock` — 一键解锁唐门工坊：`dl_tm_story` 设为 5（全部内容开放）、`dl_tm_fight=0`、`dl_tm_harvest=0`、移除禁飞标签；`dl_tm_passive=7`（紫极魔瞳 + 玄玉手 + 控鹤擒龙全学会）、`dl_herb_mask=31`（五色仙草图鉴全满）；授 5 个唐门隐藏进度；发放 唐门·秘境令 ×1、金魂币 500、魂环结晶 30、魂骨碎片 30、普通药草 20、冰火灵液 10、八角玄冰草 / 烈火杏娇疏 / 水仙玉肌骨 / 望穿秋水露 各 1、绮罗郁金香多枚。")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_trial_win` — 直接通过唐门试炼：清除机关傀·墨问（19500 血）与其模型 / 锚点，`dl_tm_story=3`、`dl_tm_fight=0`、移除禁飞标签，授任务 / 秘境 / 试炼通关进度（可找守碑人前往药园）。")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_garden_win` — 直接通过药园守护兽：清除冰火毒蛟（24650 血）与模型 / 锚点，`dl_tm_story=5`、`dl_tm_fight=0`、`dl_tm_harvest=0`、移除禁飞标签，授任务 / 秘境 / 试炼 / 药园通关进度（药园开放）。")
add.append("")
add.append("### 二、唐门工坊与魂骨")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_workshop_lv10` — 锻造与炼药直升 Lv.10（满级）：`dl_forge_lv=10`、`dl_forge_exp=0`、`dl_alch_lv=10`、`dl_alch_exp=0`，全部 17 个配方解锁。")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_bones_max` — 穿戴六部位满配十万年魂骨（品质 q=4）：头骨·精神、躯干骨·生命、左臂骨·力量、右臂骨·火、左腿骨·疾风、右腿骨·冰；`dl_bone=6`、`dl_sb_migrated=1`。")
add.append("")
add.append("- `/function douluo:gameplay/tangmen/cheat_bones_reset` — 清空全部魂骨：`dl_sb_q0..q5`、`dl_sb_a0..a5` 清零，`dl_bone=0`、`dl_sb_migrated=1`（不返还旧骨与材料）。")
add.append("")
add.append("### 三、修为直加（原版经验 1:1 转修为）")
add.append("")
add.append("- `/function douluo:gameplay/train/qt_exp_<N>` — 直接为执行者增加 N 点魂师修为；N 共 23 档：20、30、40、50、60、80、100、120、150、180、200、250、300、350、400、500、600、700、800、1000、1200、1500、3000（FTB 任务书奖励走同一通道）。")
add.append("")
add.append("- `/scoreboard players set #gain_award dl_tmp <N>` → `/function douluo:gameplay/train/gain_award` — 自定义任意数值：先写入伪玩家 `#gain_award`，再执行 gain_award 给执行者加 N 修为。")
add.append("")
add.append("- `/function douluo:gameplay/train/gain_1`、`gain_5`、`gain_10`、`gain_30`、`gain_60` — 旧版固定档位修为发放（仍可用）。")
add.append("")
add.append("### 四、唐门秘境传送与剧情按钮触发器")
add.append("")
add.append("- `/execute in douluo:tangmen_realm run tp @s 0.5 -16.0 26.5 180 0` — 传送到唐门秘境·遗址正门入口（守碑人墨问在 (0,-16,18)，主殿 x[-18,18] z[-34,-18]）。")
add.append("")
add.append("- `/execute in douluo:tangmen_realm run tp @s 38.5 -16.0 56.5 -90 0` — 传送到冰火两仪眼药园西门（独孤博 (67,-16,56)，药园守护兽出生 (56,-16,44)，泉眼 (56,56)）。")
add.append("")
add.append("- `/execute in douluo:tangmen_realm run tp @s -45.5 -16.0 -56.5 90 0` — 传送到唐门试炼场入口（仅传送不触发战斗；试炼场中心 (-56,-56)，墨问出生 (-56,-16,-56)）。")
add.append("")
add.append("- `/execute in minecraft:overworld run tp @s 1346.5 72.0 -1670.0 180 0` — 传送到天斗城工坊街·楼高（1345,72,-1673）身旁。")
add.append("")
add.append("| trigger | 作用 | 前置 |")
add.append("|---|---|---|")
add.append("| `/trigger dl_trigger set 136` | 楼高：接下委托（给秘境令 ×1、普通药草 ×4、冰火灵液 ×1、金魂币 ×30；`dl_tm_story 0→1`） | 阶段 0 |")
add.append("| `/trigger dl_trigger set 138` | 守碑人：开始唐门试炼（传送试炼场并生成机关傀·墨问） | `dl_tm_story ≥ 1` |")
add.append("| `/trigger dl_trigger set 139` | 守碑人：前往冰火两仪眼药园（传送到药园西门） | `dl_tm_story ≥ 3` |")
add.append("| `/trigger dl_trigger set 141` | 独孤博：挑战药园守护兽·冰火毒蛟 | `dl_tm_story ≥ 3` |")
add.append("| `/trigger dl_trigger set 142` | 独孤博：采集药草（普通药草 ×5、冰火灵液 ×1、金魂币 ×15；冷却 600 秒） | `dl_tm_story ≥ 5` 且冷却为 0 |")
add.append("| `/trigger dl_trigger set 143` | 守碑人：离开唐门秘境（返回天斗城工坊街） | 无 |")
add.append("")
add.append("### 五、唐门系统状态与计分板")
add.append("")
add.append("| 计分板 / 标签 | 含义 |")
add.append("|---|---|")
add.append("| `dl_tm_story` | 唐门支线进度：0 未接委托 → 1 已接委托（可进秘境）→ 2 试炼进行中 → 3 试炼通过（可去药园）→ 4 守护兽战斗中 → 5 药园开放 · 自由经营 |")
add.append("| `dl_tm_fight` | 唐门战斗状态：0 无 ｜ 1 试炼（墨问）｜ 2 药园守护兽（冰火毒蛟）；非 0 时叠加禁飞标签 `dl_nofly`，胜利 / 离开后清除 |")
add.append("| `dl_tm_harvest` | 药园采集冷却（秒，600 → 0） |")
add.append("| `dl_tm_passive` | 唐门绝学被动位掩码：bit0 紫极魔瞳（气运 +1.0 + 常驻夜视）、bit1 玄玉手（护甲韧性 +1.0、攻击伤害 +0.5）、bit2 控鹤擒龙（击退抗性 +8%、移速 +1%） |")
add.append("| `dl_herb_mask` | 仙草首次炼化位掩码（bit0 绮罗郁金香 +0.5 生命＋首次 +30 修为、bit1 八角玄冰草 护甲 +1、bit2 烈火杏娇疏 攻击 +0.5、bit3 水仙玉肌骨 移速 +1.5%、bit4 望穿秋水露 生命 +1.0） |")
add.append("| `dl_forge_lv / dl_forge_exp`、`dl_alch_lv / dl_alch_exp` | 锻造 / 炼药职业等级（Lv.1~10）与经验；升到下一级所需 `20 + (lv-1) × 15` |")
add.append("| `dl_bone`、`dl_sb_q0..q5`、`dl_sb_a0..a5` | 已吸收魂骨数量、六部位各自品质（0~4）与属性（0~8） |")
add.append("| `dl_nofly` | 禁飞标签：Boss 场地 / 维度（`douluo:boss_arena`）或唐门战斗中禁止 40 级飞行 |")
add.append("")

md = md.rstrip("\n") + "\n" + "\n".join(add)
MD.write_text(md, encoding="utf-8", newline="\n")
print("help updated:", len(help_src.splitlines()), "lines;", len(dir_src.splitlines()), "dir lines;", len(tg), "tangmen page lines")
print("md lines:", len(md.splitlines()), "marker count:", md.count(marker), "80级:", md.count("需魂力 80 级"))