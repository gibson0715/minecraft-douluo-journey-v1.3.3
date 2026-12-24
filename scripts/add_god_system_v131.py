# -*- coding: utf-8 -*-
from pathlib import Path
ROOT = Path(r"D:\Users\32088\桌面\mc")
DP = ROOT / "work_gameplay" / "datapack" / "douluo_gameplay" / "data" / "douluo"
FN = DP / "functions" / "gameplay"
G = FN / "god"
G.mkdir(parents=True, exist_ok=True)

def W(path, text):
    path.write_text(text.strip() + "\n", encoding="utf-8")

W(G / "tick.mcfunction", """
scoreboard players add @s dl_god_id 0
scoreboard players add @s dl_god_done 0
scoreboard players add @s dl_god_ring 0
scoreboard players add @s dl_god_skill 0
execute if score @s dl_god matches 1.. if score @s dl_god_id matches 0 if entity @s[tag=dl_god_seagod] run function douluo:gameplay/god/migrate_seagod
""")

W(G / "migrate_seagod.mcfunction", """
scoreboard players set @s dl_god_id 1
tag @s add dl_god
tag @s add dl_god_seagod
execute if score @s dl_god_done matches 0 run function douluo:gameplay/god/finalize
""")

def ascend(fn, gid, tag, name, flavor):
    W(G / fn, f"""
execute if score @s dl_god_done matches 1 run tellraw @s {{"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}}
execute if score @s dl_god_id matches 1.. run tellraw @s {{"text":"你已继承神位，一位魂师只能拥有一个神位。","italic":false,"color":"red"}}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 run scoreboard players set @s dl_god_id {gid}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches {gid} run tag @s add {tag}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches {gid} run tellraw @s {{"text":"{flavor}","italic":false,"color":"gold","bold":true}}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches {gid} run function douluo:gameplay/god/finalize
""")

ascend("ascend_seagod.mcfunction", 1, "dl_god_seagod", "海神", "海神九考圆满——你继承了「海神」神位！")
ascend("ascend_asura.mcfunction", 2, "dl_god_asura", "修罗神", "百胜杀神、觉醒杀神领域并击败杀戮之王唐晨——你继承了「修罗神」神位！")
ascend("ascend_angel.mcfunction", 3, "dl_god_angel", "天使神", "六翼天使的圣光洗礼——你继承了「天使神」神位！")
ascend("ascend_rakshasa.mcfunction", 4, "dl_god_rakshasa", "罗刹神", "深海魔鲸王的凶煞已被你镇压——你继承了「罗刹神」神位！")
ascend("ascend_food.mcfunction", 5, "dl_god_food", "食神", "食神宴已成——你继承了「食神」神位！")
ascend("ascend_jiucai.mcfunction", 6, "dl_god_jiucai", "九彩神女", "九彩莲台绽放——你继承了「九彩神女」神位！")

W(G / "finalize.mcfunction", """
execute if score @s dl_god_done matches 1 run return 0
scoreboard players set @s dl_god 1
scoreboard players set @s dl_god_done 1
scoreboard players set @s dl_god_ring 1
scoreboard players set @s dl_god_skill 1
scoreboard players set @s dl_ring10 6
tag @s add dl_god
title @s title {"text":"神 位 降 临","color":"gold","bold":true,"italic":false}
title @s subtitle {"text":"神赐魂环 · 第十魂技解锁 · 全属性 +30%","color":"yellow","bold":true,"italic":false}
title @s times 12 90 24
playsound douluo:true_body master @a ~ ~ ~ 1.0 0.75
playsound minecraft:ui.toast.challenge_complete master @a ~ ~ ~ 0.9 0.8
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.6 1.2 0.25 160
particle minecraft:glow ~ ~1 ~ 1.6 1.8 1.6 0.2 120
particle minecraft:end_rod ~ ~1 ~ 1.0 1.4 1.0 0.1 60
tellraw @s [{"text":"【神位传承】","color":"gold","bold":true},{"text":"你获得了金色「神赐魂环」（第十魂环），第十魂技·神技已解锁！","color":"yellow"}]
tellraw @s [{"text":"神位加成：","color":"gold"},{"text":"生命、攻击、护甲、韧性、移动速度全部 +30%；头顶封号前将显示你的金色神位之名。","color":"white"}]
tellraw @s [{"text":"提示：1~9 魂环只对应 1~9 魂技；第十魂技必须完成神位考验后方可施展（数字键 0 / 长按 R 滚轮）。","color":"gray"}]
tellraw @s [{"text":"一位魂师只能继承一个神位，神位剧情为单线；请谨慎选择你的道路。","color":"gray"}]
""")

# 食神宴：面包、熟牛排、金苹果、蛋糕、蜂蜜瓶 各 1
W(G / "trial_food.mcfunction", """
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，无法再接受其他神位考验。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"食神考验需要魂力达到 90 级。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"食神考验需要九环圆满（吸收九枚魂环）。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run function douluo:gameplay/god/try_food
""")
W(G / "try_food.mcfunction", """
scoreboard players set #f1 dl_tmp 0
scoreboard players set #f2 dl_tmp 0
scoreboard players set #f3 dl_tmp 0
scoreboard players set #f4 dl_tmp 0
scoreboard players set #f5 dl_tmp 0
execute store result score #f1 dl_tmp run clear @s minecraft:bread 0
execute store result score #f2 dl_tmp run clear @s minecraft:cooked_beef 0
execute store result score #f3 dl_tmp run clear @s minecraft:golden_apple 0
execute store result score #f4 dl_tmp run clear @s minecraft:cake 0
execute store result score #f5 dl_tmp run clear @s minecraft:honey_bottle 0
execute if score #f1 dl_tmp matches 1.. if score #f2 dl_tmp matches 1.. if score #f3 dl_tmp matches 1.. if score #f4 dl_tmp matches 1.. if score #f5 dl_tmp matches 1.. run function douluo:gameplay/god/try_food_ok
execute unless score #f1 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：面包 ×1","italic":false,"color":"yellow"}
execute unless score #f2 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：熟牛排 ×1","italic":false,"color":"yellow"}
execute unless score #f3 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：金苹果 ×1","italic":false,"color":"yellow"}
execute unless score #f4 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：蛋糕 ×1","italic":false,"color":"yellow"}
execute unless score #f5 dl_tmp matches 1.. run tellraw @s {"text":"食神宴尚缺：蜂蜜瓶 ×1","italic":false,"color":"yellow"}
""")
W(G / "try_food_ok.mcfunction", """
clear @s minecraft:bread 1
clear @s minecraft:cooked_beef 1
clear @s minecraft:golden_apple 1
clear @s minecraft:cake 1
clear @s minecraft:honey_bottle 1
function douluo:gameplay/god/ascend_food
""")

# 九彩莲台：九种染料各 1
W(G / "trial_jiucai.mcfunction", """
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂。","italic":false,"color":"red"}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已继承神位，无法再接受其他神位考验。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"九彩神女考验需要魂力达到 90 级。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"九彩神女考验需要九环圆满（吸收九枚魂环）。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run function douluo:gameplay/god/try_jiucai
""")
dye = ["red_dye", "orange_dye", "yellow_dye", "lime_dye", "blue_dye",
       "purple_dye", "magenta_dye", "cyan_dye", "pink_dye"]
lines = []
for i, d in enumerate(dye, start=1):
    lines.append(f"scoreboard players set #j{i} dl_tmp 0")
for i, d in enumerate(dye, start=1):
    lines.append(f"execute store result score #j{i} dl_tmp run clear @s minecraft:{d} 0")
cond = " ".join(f"if score #j{i} dl_tmp matches 1.." for i in range(1, 10))
lines.append(f"execute {cond} run function douluo:gameplay/god/try_jiucai_ok")
names = ["红", "橙", "黄", "绿", "蓝", "紫", "品红", "青", "粉"]
for i, nm in enumerate(names, start=1):
    lines.append(f"execute unless score #j{i} dl_tmp matches 1.. run tellraw @s {{\"text\":\"九彩莲台尚缺：{nm}色染料 ×1\",\"italic\":false,\"color\":\"yellow\"}}")
W(G / "try_jiucai.mcfunction", "\n".join(lines))
clr = "\n".join(f"clear @s minecraft:{d} 1" for d in dye)
W(G / "try_jiucai_ok.mcfunction", clr + "\nfunction douluo:gameplay/god/ascend_jiucai")

# 直接继承校验（防止绕过对话）
def gate_ascend(fn, require_tag=None, req_items=None):
    pass

# 老存档海神迁移：second_tick 里执行 tick
st = FN / "global" / "second_tick.mcfunction"
txt = st.read_text(encoding="utf-8")
if "gameplay/god/tick" not in txt:
    txt = txt.replace("execute as @a run function douluo:gameplay/storyline/ftb_sync\n",
                      "execute as @a run function douluo:gameplay/storyline/ftb_sync\n"
                      "execute as @a run function douluo:gameplay/god/tick\n", 1)
    st.write_text(txt, encoding="utf-8")

# 新增计分项
load = FN / "load.mcfunction"
txt = load.read_text(encoding="utf-8")
for obj in ["dl_god_id", "dl_god_done", "dl_god_ring", "dl_god_skill", "dl_ring10"]:
    if f"add {obj} " not in txt:
        txt += f"scoreboard objectives add {obj} dummy\n"
load.write_text(txt, encoding="utf-8")

# pass_9：改走统一神位结算（金色第十环/第十魂技/30% 属性）
p9 = FN / "seagod" / "pass_9.mcfunction"
txt = p9.read_text(encoding="utf-8")
old = "scoreboard players set @s dl_god 1\ntag @s add dl_god\ntag @s add dl_god_seagod\n"
if old in txt:
    txt = txt.replace(old, "function douluo:gameplay/god/ascend_seagod\n", 1)
    p9.write_text(txt, encoding="utf-8")

# 第十魂技门槛：1~9 魂环只给 1~9 魂技；第十魂技必须 dl_god_skill=1
for w in range(1, 17):
    p = FN / "skills" / f"unlock_w{w}.mcfunction"
    if p.exists():
        lines = [l for l in p.read_text(encoding="utf-8").splitlines() if f"give_{w}_10" not in l]
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
W(FN / "skills" / "cast_10.mcfunction", """
execute unless score @s dl_awakened matches 1 run tellraw @s {"text":"你尚未觉醒武魂，无法施展魂技。","italic":false,"color":"red"}
execute if score @s dl_awakened matches 1 unless score @s dl_god_skill matches 1 run tellraw @s {"text":"第十魂技·神技尚未解锁：需先完成神位考验并继承神位。","italic":false,"color":"gold"}
execute if score @s dl_awakened matches 1 if score @s dl_god_skill matches 1 run function douluo:gameplay/skills/try_10
""")

# Boss 胜利标签（用于神位考验）
for fn, tag in [("boss/reward_bi_dong.mcfunction", "dl_boss_bi_dong_win"),
                ("boss/reward_deep_sea_whale.mcfunction", "dl_boss_whale_win")]:
    p = FN / fn
    txt = p.read_text(encoding="utf-8")
    if tag not in txt:
        txt += f"tag @s add {tag}\n"
        p.write_text(txt, encoding="utf-8")

# NPC 对话追加神位入口
def append_talk(name, text):
    p = FN / "story" / f"talk_{name}.mcfunction"
    txt = p.read_text(encoding="utf-8")
    if "神位" not in txt:
        p.write_text(txt.rstrip() + "\n" + text.strip() + "\n", encoding="utf-8")

append_talk("tang_chen", """
tellraw @s {"text":"── 修罗神位传承 ──","italic":false,"color":"dark_red","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承修罗神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"修罗神考：需魂力达到 90 级、九环圆满，并在杀戮之都达成百胜、击败杀戮之王唐晨。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"修罗神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_killing_domain_awakened] run tellraw @s {"text":"修罗神考：先在杀戮之都达成百胜，再击败杀戮之王·唐晨，觉醒杀神领域。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_killing_domain_awakened] run tellraw @s [{"text":"👑 继承修罗神位（单线选择，继承后无法更改）","color":"dark_red","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/ascend_asura"},"hoverEvent":{"action":"show_text","contents":"完成修罗神考，获得金色神赐魂环、第十魂技与全属性+30%"}}]
""")

append_talk("qian_renxue", """
tellraw @s {"text":"── 天使神位传承 ──","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承天使神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"天使神考：需魂力达到 90 级、九环圆满，并击败教皇比比东。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"天使神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_boss_bi_dong_win] run tellraw @s {"text":"天使神考：先去武魂城教皇殿击败教皇·比比东。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_boss_bi_dong_win] run tellraw @s [{"text":"👑 继承天使神位（单线选择，继承后无法更改）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/ascend_angel"},"hoverEvent":{"action":"show_text","contents":"完成天使神考，获得金色神赐魂环、第十魂技与全属性+30%"}}]
""")

append_talk("bi_dong", """
tellraw @s {"text":"── 罗刹神位传承 ──","italic":false,"color":"dark_purple","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承罗刹神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"罗刹神考：需魂力达到 90 级、九环圆满，并击败深海魔鲸王。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"罗刹神考：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. unless entity @s[tag=dl_boss_whale_win] run tellraw @s {"text":"罗刹神考：先前往瀚海城港口外海击败深海魔鲸王。","italic":false,"color":"yellow"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. if entity @s[tag=dl_boss_whale_win] run tellraw @s [{"text":"👑 继承罗刹神位（单线选择，继承后无法更改）","color":"dark_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/ascend_rakshasa"},"hoverEvent":{"action":"show_text","contents":"完成罗刹神考，获得金色神赐魂环、第十魂技与全属性+30%"}}]
""")

append_talk("oscar", """
tellraw @s {"text":"── 食神位传承 ──","italic":false,"color":"gold","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承食神位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"食神考验：需魂力达到 90 级、九环圆满，并备齐食神宴食材。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"食神考验：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run tellraw @s [{"text":"🍖 呈上食神宴：面包、熟牛排、金苹果、蛋糕、蜂蜜瓶各 1（单线选择）","color":"gold","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_food"},"hoverEvent":{"action":"show_text","contents":"消耗上述五种食材，完成食神考验，继承食神位"}}]
""")

append_talk("ning_rongrong", """
tellraw @s {"text":"── 九彩神女位传承 ──","italic":false,"color":"light_purple","bold":true}
execute if score @s dl_god_done matches 1 run tellraw @s {"text":"你已拥有神位，无法再继承九彩神女位。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 unless score @s dl_power matches 90.. run tellraw @s {"text":"九彩神女考验：需魂力达到 90 级、九环圆满，并备齐九彩染料。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"九彩神女考验：需九环圆满（吸收九枚魂环）。","italic":false,"color":"gray"}
execute if score @s dl_god_done matches 0 if score @s dl_power matches 90.. if score @s dl_rings matches 9.. run tellraw @s [{"text":"🌈 点亮九彩莲台：红/橙/黄/绿/蓝/紫/品红/青/粉 染料各 1（单线选择）","color":"light_purple","bold":true,"clickEvent":{"action":"run_command","value":"/function douluo:gameplay/god/trial_jiucai"},"hoverEvent":{"action":"show_text","contents":"消耗九种染料，完成九彩神女考验，继承九彩神女位"}}]
""")

print("god system datapack ready")
