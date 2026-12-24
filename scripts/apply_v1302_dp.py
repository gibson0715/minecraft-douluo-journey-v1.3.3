# -*- coding: utf-8 -*-
"""V1.3.0 增量（金币栏 / 商城 / 魂导器）：改写数据包。
- 旧金魂币物品发放（give snowball{...CustomModelData:2201...} N）→ scoreboard players add @s dl_gold N
- tavern_buy 改为检查/扣除金币栏 dl_gold
- refund/common_coin_gold 改为金币栏 +1
- load.mcfunction 追加 dl_gold / dl_tool 目标
- 新增商人 NPC 常驻生成/扫描/对话/商城入口函数；同步 second_tick、story scan/prompt_show/talk_dispatch
- help 与 help_cheats 追加金币栏/商城/魂导器说明与作弊项
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay"
FN = DP / "data" / "douluo" / "functions"

MAT_NAME = "万宝商会掌柜 · 钱通"
TOOL_NAME = "魂导器阁主 · 墨衡"
MAT_POS = (-1827, 66, 539)
TOOL_POS = (-1817, 66, 545)


def jd(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8")


def strip_block(text, begin, end):
    """去掉已存在的 begin..end 标记块（含结尾换行）。"""
    pat = re.compile(r"\n?# " + re.escape(begin) + r".*?# " + re.escape(end) + r"\n?", re.S)
    return pat.sub("\n", text)


def append_before_end_marker(text, begin, end, block):
    text = strip_block(text, begin, end)
    if not text.endswith("\n"):
        text += "\n"
    return text + f"# {begin}\n" + block.rstrip("\n") + f"\n# {end}\n"


# ---------------------------------------------------------------- 1. 金魂币发放转换
GOLD_GIVE_RE = re.compile(r'^(.*?)give @s minecraft:snowball\{[^\n]*?CustomModelData:2201[^\n]*?\} (\d+)$')
converted = 0
converted_total = 0
untouched_2201 = []
for p in sorted(FN.rglob("*.mcfunction")):
    lines = read(p).splitlines()
    changed = False
    out = []
    for ln in lines:
        s = ln.strip()
        if "CustomModelData:2201" in s and s.startswith(("give ", "execute ")) and " give " in (" " + s + " ") and "scoreboard " not in s:
            # 只处理单条 give @s 语句，且不是 clear / summon / tellraw
            m = GOLD_GIVE_RE.match(s)
            if m:
                prefix = m.group(1).strip()
                n = int(m.group(2))
                rep = (prefix + " " if prefix else "") + f"scoreboard players add @s dl_gold {n}"
                out.append(rep)
                converted += 1
                converted_total += n
                changed = True
                continue
            # execute 里不含闭合的单独 give，可能是嵌套 tellraw 等
            untouched_2201.append((str(p.relative_to(FN)), s[:160]))
        out.append(ln)
    if changed:
        write(p, "\n".join(out) + "\n")

# split 型：execute if ... run 前缀已由 (.*?) 捕获；再检查是否还有 give ...2201
leftover = []
for p in sorted(FN.rglob("*.mcfunction")):
    for i, ln in enumerate(read(p).splitlines(), 1):
        if re.search(r'\bgive\b[^\n]*CustomModelData:2201', ln):
            leftover.append((str(p.relative_to(FN)), i, ln[:180]))

# ---------------------------------------------------------------- 2. tavern_buy 改写
tb_path = FN / "gameplay" / "storyline" / "tavern_buy.mcfunction"
tb = read(tb_path).splitlines()
new_tb = []
phase = 0
for ln in tb:
    s = ln.strip()
    if s.startswith("scoreboard players set #v35_cnt dl_tmp 0"):
        new_tb.append("scoreboard players set #v35_has dl_tmp 0")
        new_tb.append("execute if score @s dl_gold matches 1.. run scoreboard players set #v35_has dl_tmp 1")
        new_tb.append("execute if score #v35_has dl_tmp matches 1 run scoreboard players remove @s dl_gold 1")
        phase = 1
        continue
    if phase == 1 and ("#v35_cnt" in s or "clear @s" in s and "2201" in s):
        continue
    if "clear @s" in s and "CustomModelData:2201" in s:
        continue
    if "tellraw" in s and "score" in s and "#v35_cnt" in s:
        s = s.replace("{\"score\":{\"name\":\"#v35_cnt\",\"objective\":\"dl_tmp\"}}", "{\"score\":{\"name\":\"@s\",\"objective\":\"dl_gold\"}}")
        ln = ln.replace("{\"score\":{\"name\":\"#v35_cnt\",\"objective\":\"dl_tmp\"}}", "{\"score\":{\"name\":\"@s\",\"objective\":\"dl_gold\"}}")
    new_tb.append(ln)
write(tb_path, "\n".join(new_tb) + "\n")

# 检查 tavern_buy 结果
tbt = read(tb_path)
if "2201" in tbt:
    print("WARN tavern_buy still mentions 2201:", [l for l in tbt.splitlines() if "2201" in l])
if "v35_cnt" in tbt:
    print("WARN tavern_buy still mentions v35_cnt:", [l[:200] for l in tbt.splitlines() if "v35_cnt" in l])

# ---------------------------------------------------------------- 3. common_coin_gold 改为金币栏 +1
write(FN / "gameplay" / "items" / "refund" / "common_coin_gold.mcfunction",
      "scoreboard players add @s dl_gold 1\n")

# ---------------------------------------------------------------- 4. load.mcfunction 追加目标
load_path = FN / "gameplay" / "load.mcfunction"
load_t = read(load_path)
for obj in ("dl_gold", "dl_tool"):
    if f"scoreboard objectives add {obj} " not in load_t:
        if not load_t.endswith("\n"):
            load_t += "\n"
        load_t += f"scoreboard objectives add {obj} dummy\n"
write(load_path, load_t)

# ---------------------------------------------------------------- 5. 商人 NPC 函数
shop_dir = FN / "gameplay" / "shop"
shop_dir.mkdir(parents=True, exist_ok=True)


def ensure_block(npc_id, pos, cmd, main_name, sub_name, keep_suffix):
    x, y, z = pos
    keep = f"dl_keep_v1302_{npc_id}"
    out = []
    for etype, tag in (("minecraft:marker", f"dl_story_{npc_id}"),
                       ("minecraft:item_display", f"dl_story_model_{npc_id}"),
                       ("minecraft:text_display", f"dl_story_name_{npc_id}")):
        out.append(f"execute in minecraft:overworld positioned {x} {y} {z} as @e[type={etype},tag={tag},sort=nearest,limit=1] run tag @s add {keep}")
        out.append(f"execute in minecraft:overworld run kill @e[type={etype},tag={tag},tag=!{keep}]")
        out.append(f"execute in minecraft:overworld run tag @e[type={etype},tag={keep},tag={tag}] remove {keep}")
    out.append(f"execute in minecraft:overworld positioned {x} {y} {z} unless entity @e[type=minecraft:marker,tag=dl_story_{npc_id},tag=dl_v1302,distance=..10] run summon minecraft:marker {x} {y} {z} {{Tags:[\"dl_story_npc\",\"dl_story_{npc_id}\",\"dl_v1302\"]}}")
    out.append(f"execute in minecraft:overworld positioned {x} {y} {z} unless entity @e[type=minecraft:item_display,tag=dl_story_model_{npc_id},tag=dl_v1302,distance=..24] run summon minecraft:item_display {x} {y + 0.5} {z} {{Tags:[\"dl_story_model\",\"dl_story_model_{npc_id}\",\"dl_v1302\"],item:{{id:\"minecraft:amethyst_shard\",Count:1b,tag:{{CustomModelData:{cmd}}}}},transformation:{{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[1.0f,1.0f,1.0f]}},view_range:32.0f}}")
    text_json = '{"text":"' + main_name + '","color":"gold","bold":true,"extra":[{"text":"\\\\n' + sub_name + '","color":"gray","bold":false}]}'
    out.append(f"execute in minecraft:overworld positioned {x} {y} {z} unless entity @e[type=minecraft:text_display,tag=dl_story_name_{npc_id},tag=dl_v1302,distance=..24] run summon minecraft:text_display {x} {y + 2.2} {z} {{Tags:[\"dl_story_name\",\"dl_story_name_{npc_id}\",\"dl_v1302\"],billboard:\"center\",alignment:\"center\",background:0,shadow:1b,see_through:0b,view_range:32.0f,text:'{text_json}'}}")
    return "\n".join(out)


merchant_fn = []
merchant_fn.append("# V1.3.0 商人 NPC：常驻圣魂村（由 second_tick 在玩家靠近圣魂村时调用；自身全量保持/清理，不会重复生成）")
merchant_fn.append(ensure_block("mat_merchant", MAT_POS, 7046, "万宝商会掌柜 · 钱通", "天斗城 · 万宝商会 | 材料商人", "mat"))
merchant_fn.append(ensure_block("tool_merchant", TOOL_POS, 7047, "魂导器阁主 · 墨衡", "星罗城 · 魂导器阁 | 魂导器商人", "tool"))
write(shop_dir / "ensure_merchants.mcfunction", "\n".join(merchant_fn) + "\n")

# 对话函数
def tellraw(obj):
    return "tellraw @s " + jd(obj)


def click_btn(label, cmd, hover, color="gold"):
    return {
        "text": label, "color": color, "bold": True, "italic": False,
        "clickEvent": {"action": "run_command", "value": cmd},
        "hoverEvent": {"action": "show_text", "contents": {"text": hover, "italic": False}},
    }


def click_line(parts):
    return "tellraw @s " + jd(parts)


mat_talk = []
mat_talk.append(tellraw({"text": "===== 万宝商会掌柜 · 钱通 =====", "color": "gold", "bold": True, "italic": False}))
mat_talk.append(tellraw({"text": "“客官是魂师吧？在下钱通，天斗城万宝商会掌柜。跑矿挖井下苦力的事交给旁人，您只要备好金魂币，矿石、金属、宝石、药草、魂环结晶、魂骨碎片，我军商会一应俱全。”", "color": "white", "italic": False}))
mat_talk.append(tellraw({"text": "“金魂币不必成袋背着——全大陆的钱庄都已鉴印，您只要看一眼右上角金币栏的余额，买多少直接从里头扣。”", "color": "yellow", "italic": False}))
mat_talk.append(click_line([click_btn("[打开万宝商会 · 材料商城]", "/douluo_shop mats", "打开商城 UI：左侧选择商品，右侧调整购买数量（-10/-1/+1/+10/+64/最大/重置），金魂币不足会提示", "gold")]))
mat_talk.append(tellraw({"text": "（温馨提示：右上角金币栏显示当前金魂币余额；商城购买同样支持批量选择数量）", "color": "gray", "italic": False}))
write(shop_dir / "talk_mat_merchant.mcfunction", "\n".join(mat_talk) + "\n")

tool_talk = []
tool_talk.append(tellraw({"text": "===== 魂导器阁主 · 墨衡 =====", "color": "gold", "bold": True, "italic": False}))
tool_talk.append(tellraw({"text": "“魂导器，夺天地之造化。在下墨衡，星罗城魂导器阁主。空间存储类魂导器能内辟乾坤，替你多背二十格、乃至一百格的行囊。”", "color": "white", "italic": False}))
tool_talk.append(tellraw({"text": "“魂导器珍稀，五档明码标价：明月囊一千、乾坤袋一千八、百宝锦囊两千八、瀚海乾坤囊三千八、二十四桥明月夜五千金魂币。整个斗罗大陆，只有我墨衡这间阁里卖。”", "color": "yellow", "italic": False}))
tool_talk.append(click_line([click_btn("[打开魂导器阁 · 魂导器商城]", "/douluo_shop tools", "打开商城 UI：五档空间存储魂导器可选，支持批量选择数量购买", "gold")]))
tool_talk.append(tellraw({"text": "（安装：在人物背包界面（E）左侧的魂导器槽位左键点击安装，只能安装一个；左键已安装的槽位打开存储空间，右键槽位卸下）", "color": "gray", "italic": False}))
write(shop_dir / "talk_tool_merchant.mcfunction", "\n".join(tool_talk) + "\n")

# 商城发魂导器（作弊用）
for t in range(1, 6):
    names = ["明月囊", "乾坤袋", "百宝锦囊", "瀚海乾坤囊", "二十四桥明月夜"]
    descs = ["以明月清辉淬丝的随身小囊，内藏二十格空间。", "以千年蚕丝织就的储物袋，内藏四十格空间。", "锦纹流光，百宝可纳，内藏六十格空间。", "纳瀚海之浩渺，内藏八十格空间。", "传奇魂导器，二十四桥明月相映，内藏一百格空间。"]
    caps = [20, 40, 60, 80, 100]
    colors = ["#ffffff", "#7ad86a", "#58b8ff", "#c070ff", "#ffd86a"]
    cmd = 2450 + t - 1
    name_json = jd({"text": names[t - 1], "italic": False, "color": colors[t - 1]})
    l1 = jd({"text": f"魂导器 · 存储空间 +{caps[t - 1]} 格", "italic": False, "color": "gray"})
    l2 = jd({"text": descs[t - 1], "italic": False, "color": "gray"})
    l3 = jd({"text": "在背包界面（E）左键魂导器槽位安装", "italic": False, "color": "gray"})
    # SNBT 中 JSON 字符串用单引号包裹，内部只需保证不出现单引号
    assert "'" not in l1 + l2 + l3
    give = f"give @s minecraft:snowball{{CustomModelData:{cmd},display:{{Name:'{name_json}',Lore:['{l1}','{l2}','{l3}']}}}}"
    write(shop_dir / f"give_tool_{t}.mcfunction", give + "\n")

# ---------------------------------------------------------------- 6. 挂接第二刻/扫描/提示/对话分发
st_path = FN / "gameplay" / "global" / "second_tick.mcfunction"
st = read(st_path)
st = strip_block(st, "v1302_shop_tick_begin", "v1302_shop_tick_end")
st += "# v1302_shop_tick_begin\nfunction douluo:gameplay/shop/second_tick\n# v1302_shop_tick_end\n"
write(st_path, st)
write(shop_dir / "second_tick.mcfunction",
      "execute as @a at @s if dimension minecraft:overworld positioned -1822 66 542 if entity @s[distance=..48] run function douluo:gameplay/shop/ensure_merchants\n")

scan_path = FN / "gameplay" / "story" / "scan.mcfunction"
scan_blk = "\n".join([
    "execute at @s if entity @e[type=minecraft:marker,tag=dl_story_mat_merchant,distance=..5] run scoreboard players set @s dl_story_near 144",
    "execute at @s if entity @e[type=minecraft:marker,tag=dl_story_tool_merchant,distance=..5] run scoreboard players set @s dl_story_near 145",
])
write(scan_path, append_before_end_marker(read(scan_path), "v1302_shop_begin", "v1302_shop_end", scan_blk))

prompt_path = FN / "gameplay" / "story" / "prompt_show.mcfunction"
p_lines = []
for near, label, npc, place in ((144, "[与万宝商会掌柜·钱通对话]", "万宝商会掌柜 · 钱通", "圣魂村 · 万宝商会分号"),
                                (145, "[与魂导器阁主·墨衡对话]", "魂导器阁主 · 墨衡", "圣魂村 · 魂导器阁分号")):
    p_lines.append("execute if score @s dl_story_near matches %d run tellraw @s %s" % (near, jd([
        {"text": label + " ", "color": "gold", "bold": True, "italic": False,
         "clickEvent": {"action": "run_command", "value": f"/trigger dl_trigger set {near}"},
         "hoverEvent": {"action": "show_text", "contents": f"点击与{npc}对话，打开商城界面"}},
        {"text": f"「{npc}」{place}", "italic": False, "color": "gray"}])))
    p_lines.append("execute if score @s dl_story_near matches %d run title @s actionbar %s" % (near, jd([{"text": "§e[对话界面] 与" + npc.split(" · ")[-1] + "对话", "color": "yellow", "bold": False, "italic": False}])))
    p_lines.append("execute if score @s dl_story_near matches %d run scoreboard players set @s dl_story_shown %d" % (near, near))
write(prompt_path, append_before_end_marker(read(prompt_path), "v1302_shop_prompt_begin", "v1302_shop_prompt_end", "\n".join(p_lines)))

talk_path = FN / "gameplay" / "story" / "talk_dispatch.mcfunction"
talk_blk = "\n".join([
    "execute if score @s dl_trigger matches 144 run function douluo:gameplay/shop/talk_mat_merchant",
    "execute if score @s dl_trigger matches 145 run function douluo:gameplay/shop/talk_tool_merchant",
])
write(talk_path, append_before_end_marker(read(talk_path), "v1302_shop_dispatch_begin", "v1302_shop_dispatch_end", talk_blk))

# ---------------------------------------------------------------- 7. 帮助与作弊页
help_path = FN / "gameplay" / "help.mcfunction"
help_lines = [
    tellraw({"text": "===== V1.3.0 新增：金币栏 · 商人与商城 · 魂导器 =====", "color": "gold", "bold": True, "italic": False}),
    tellraw({"text": "㉙ 金币栏：金魂币不再占背包格子！余额显示在屏幕右上角「金魂币」栏；击杀 / 采集 / 任务奖励的金魂币直接入账，旧存档里遗留的金魂币物品会被自动折算进金币栏。工坊制作与商城购买都从金币栏扣款。", "color": "white", "bold": False, "italic": False}),
    tellraw({"text": "㉚ 商人 NPC 与商城：圣魂村常驻两位商人——万宝商会掌柜·钱通（材料商，位于老杰克附近）与魂导器阁主·墨衡（魂导器商）。走近点击对话按钮后点「打开商城」，商城界面左侧选商品、右侧选数量（-10/-1/+1/+10/+64/最大/重置）并显示合计与余额不足提示。旧版各城村民商人（悬赏令、挑战令、药剂等）右键点击也会自动打开同一商城的「旧城兑换」页。", "color": "aqua", "bold": False, "italic": False}),
    tellraw({"text": "㉛ 魂导器：人物背包界面（E）左侧新增专属魂导器槽位，只能安装 1 个。空间存储型魂导器共 5 档：明月囊 +20 格（1000 金魂币）、乾坤袋 +40 格（1800）、百宝锦囊 +60 格（2800）、瀚海乾坤囊 +80 格（3800）、二十四桥明月夜 +100 格（5000）。左键槽位：空槽安装 / 已安装则打开存储空间（支持整理、分页）；右键槽位卸下。空间内物品死亡不掉落。", "color": "white", "bold": False, "italic": False}),
    click_line([{"text": "[打开商城 · 金币栏 · 魂导器作弊指令]", "color": "gold", "bold": True, "italic": False,
                 "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/help_cheats/shop"},
                 "hoverEvent": {"action": "show_text", "contents": {"text": "查看并一键执行金币栏、商城、魂导器相关作弊 / 快捷指令", "italic": False}}}]),
]
write(help_path, append_before_end_marker(read(help_path), "v1302_shop_help_begin", "v1302_shop_help_end", "\n".join(help_lines)))

hc_path = FN / "gameplay" / "help_cheats.mcfunction"
hc_line = click_line([{"text": "[⑬ 金币栏 · 商城 · 魂导器（V1.3.0）]", "color": "gold", "bold": True, "italic": False,
                      "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/help_cheats/shop"},
                      "hoverEvent": {"action": "show_text", "contents": {"text": "金币栏加钱 / 清零、打开两个商城、直接获得五档魂导器、传送到商人广场", "italic": False}}}])
write(hc_path, append_before_end_marker(read(hc_path), "v1302_shop_hc_begin", "v1302_shop_hc_end", hc_line))

shop_cheat = [
    tellraw({"text": "===== 金币栏 · 商城 · 魂导器 · 作弊 / 快捷指令 =====", "color": "gold", "bold": True, "italic": False}),
    tellraw({"text": "以下每条均可点击执行。金币栏余额即记分板 dl_gold；商城购买和魂导器安装完全等价于正常玩法。", "color": "gray", "bold": False, "italic": False}),
]
for amount, desc in ((100, "金币栏加 100 金魂币"), (1000, "金币栏加 1000 金魂币"), (5000, "金币栏加 5000 金魂币")):
    shop_cheat.append(click_line([{"text": f"[{desc}]", "color": "aqua", "bold": False, "italic": False,
                                   "clickEvent": {"action": "run_command", "value": f"/scoreboard players add @s dl_gold {amount}"},
                                   "hoverEvent": {"action": "show_text", "contents": {"text": f"执行 scoreboard players add @s dl_gold {amount}", "italic": False}}}]))
shop_cheat.append(click_line([{"text": "[金币栏清零]", "color": "red", "bold": False, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/scoreboard players set @s dl_gold 0"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "把金币栏余额设为 0", "italic": False}}}]))
shop_cheat.append(click_line([{"text": "[传送到圣魂村 · 商人广场（钱通与墨衡所在地）]", "color": "green", "bold": True, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/execute in minecraft:overworld run tp @s -1822.5 66.0 542.5 0 0"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "传送至圣魂村出生点，两位商人就在附近", "italic": False}}}]))
shop_cheat.append(click_line([{"text": "[打开万宝商会 · 材料商城界面]", "color": "gold", "bold": True, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/douluo_shop mats"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "执行 /douluo_shop mats，打开材料商城 UI", "italic": False}}}]))
shop_cheat.append(click_line([{"text": "[打开魂导器阁 · 魂导器商城界面]", "color": "gold", "bold": True, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/douluo_shop tools"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "执行 /douluo_shop tools，打开魂导器商城 UI", "italic": False}}}]))
tool_names = ["明月囊（+20格，1000金魂币）", "乾坤袋（+40格，1800金魂币）", "百宝锦囊（+60格，2800金魂币）", "瀚海乾坤囊（+80格，3800金魂币）", "二十四桥明月夜（+100格，5000金魂币）"]
for t in range(1, 6):
    shop_cheat.append(click_line([{"text": f"[获得魂导器：{tool_names[t - 1]}]", "color": "light_purple", "bold": False, "italic": False,
                                   "clickEvent": {"action": "run_command", "value": f"/function douluo:gameplay/shop/give_tool_{t}"},
                                   "hoverEvent": {"action": "show_text", "contents": {"text": f"发放 1 件「{tool_names[t - 1].split('（')[0]}」到背包，左键背包界面左侧槽位安装", "italic": False}}}]))
shop_cheat.append(tellraw({"text": "提示：单机或 OP 可在聊天栏直接输入 /scoreboard players set @s dl_gold <数值> 设置金币栏余额；/douluo_shop mats 或 /douluo_shop tools 打开商城。", "color": "gray", "bold": False, "italic": False}))
shop_cheat.append(click_line([{"text": "[返回作弊指令目录]", "color": "gold", "bold": True, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/help_cheats"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "回到作弊指令分类目录", "italic": False}}}]))
shop_cheat.append(click_line([{"text": "[返回玩法说明]", "color": "gold", "bold": True, "italic": False,
                               "clickEvent": {"action": "run_command", "value": "/function douluo:gameplay/help"},
                               "hoverEvent": {"action": "show_text", "contents": {"text": "打开魂师玩法说明", "italic": False}}}]))
write(FN / "gameplay" / "help_cheats" / "shop.mcfunction", "\n".join(shop_cheat) + "\n")

# 物品作弊页文案：通用金魂币说明改为金币栏
items_path = FN / "gameplay" / "help_cheats" / "items.mcfunction"
it = read(items_path)
it2 = it.replace("/function douluo:gameplay/items/refund/common_coin_gold  ➜  获得 金魂币 ×1：通用货币，可在商队/NPC 处购买挑战令、悬赏令、魂骨碎片等",
                 "/function douluo:gameplay/items/refund/common_coin_gold  ➜  金币栏 +1 金魂币：金魂币不占背包，余额见右上角金币栏，可在商人商城购买材料与魂导器")
if it2 != it:
    write(items_path, it2)

# 血玛丽酒馆买酒文案若提到“金魂币物品”改一下
for p in (FN / "gameplay" / "storyline").glob("*.mcfunction"):
    t = read(p)
    t2 = t.replace("（消耗 1 枚金魂币物品）", "（从金币栏扣 1 金魂币）").replace("消耗 1 枚金魂币", "从金币栏扣 1 金魂币")
    if t2 != t:
        write(p, t2)

# ---------------------------------------------------------------- 8. 报告
print("gold give converted lines:", converted, "total gold:", converted_total)
print("untouched 2201 lines (non-give):", len(untouched_2201))
for x in untouched_2201[:10]:
    print("   ", x)
print("leftover give-2201:", leftover)
print("tavern_buy:")
print(read(tb_path))