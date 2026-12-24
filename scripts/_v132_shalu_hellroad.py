# -*- coding: utf-8 -*-
import os

BASE = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo"
FUN = os.path.join(BASE, "functions", "gameplay")
SHALU = os.path.join(FUN, "shalu")
HR = os.path.join(SHALU, "hellroad")
os.makedirs(HR, exist_ok=True)
ADV = os.path.join(BASE, "advancements", "gameplay", "shalu")
os.makedirs(ADV, exist_ok=True)

def w(p, text):
    open(p, "w", encoding="utf-8", newline="\n").write(text.strip("\n") + "\n")

JIE = r"""give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} """
SHU = r"""give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可融合为魂骨匣（随机开出百年~百万年魂骨）","italic":false,"color":"gray"}']}} """

# ---------- advancements ----------
def adv(name):
    w(os.path.join(ADV, name + ".json"), '{"criteria":{"granted":{"trigger":"minecraft:impossible"}}}')

for n in ["win_1", "win_10", "win_30", "win_50", "win_70", "win_90", "hellroad_clear"]:
    adv(n)

# ---------- hellroad ----------
w(os.path.join(HR, "entry.mcfunction"), r"""
# v132 地狱路试炼入口：踏上地狱路南端桥头（x -8..8, y 38..46, z -250..-206）即触发
execute in douluo:slaughter_city as @a[tag=!dl_hr_active,tag=!dl_hellroad_clear,x=-8..8,y=38..46,z=-250..-206] run function douluo:gameplay/shalu/hellroad/start
""")

w(os.path.join(HR, "start.mcfunction"), r"""
tag @s add dl_hr_active
scoreboard players set @s dl_hr_stage 1
scoreboard players set @s dl_hr_timer 420
title @s title {"text":"地 狱 路","color":"dark_red","bold":true}
title @s subtitle {"text":"三段拦路恶灵 · 限时 7 分钟","color":"red"}
title @s times 8 40 12
tellraw @s {"text":"【地狱路】试炼开启！须在 7 分钟内连续击破三段拦路恶灵，方可抵达杀神祭坛。","color":"dark_red","bold":true}
tellraw @s {"text":"第一段·血煞已现身前方桥面（约 0,40,-430）。沿桥一路向北即可遭遇。","color":"gold"}
playsound douluo:shalu_ambient master @s ~ ~ ~ 1.0 0.8
execute in douluo:slaughter_city positioned 0.5 40 -430 run function douluo:gameplay/shalu/hellroad/spawn_stage1
""")

def hr_spawn(tag, name, color, hp, atk, speed, scale, cmd, fx):
    return r"""kill @e[type=!minecraft:player,tag=dl_hr_boss]
kill @e[type=minecraft:item_display,tag=dl_hr_model]
summon minecraft:husk ~ ~ ~ {Tags:["dl_hr_boss","%s"],CustomName:'{"text":"%s","italic":false,"color":"%s","bold":true}',CustomNameVisible:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b},%s],PersistenceRequired:1b,Health:%sf,Attributes:[{Name:"minecraft:generic.max_health",Base:%s.0d},{Name:"minecraft:generic.attack_damage",Base:%s.0d},{Name:"minecraft:generic.movement_speed",Base:%sd},{Name:"minecraft:generic.follow_range",Base:64.0d},{Name:"minecraft:generic.knockback_resistance",Base:0.6d}],HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f],DeathLootTable:"minecraft:empty",Passengers:[{id:"minecraft:item_display",Tags:["dl_hr_model","%s_model"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:%d}},transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[%sf,%sf,%sf]},view_range:16.0f}]}""" % (tag, name, color, fx, hp, hp, atk, speed, tag, cmd, scale, scale, scale)

FX_S = "{Id:1,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
FX_R = "{Id:11,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
FX_ST = "{Id:5,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
w(os.path.join(HR, "spawn_stage1.mcfunction"), hr_spawn("dl_hr_s1", "地狱路 · 血煞", "red", 1400, 13, 0.32, 2.2, 6100, FX_S))
w(os.path.join(HR, "spawn_stage2.mcfunction"), hr_spawn("dl_hr_s2", "地狱路 · 血瞳魔", "dark_red", 3000, 19, 0.33, 2.4, 6101, FX_S + "," + FX_R))
w(os.path.join(HR, "spawn_stage3.mcfunction"), hr_spawn("dl_hr_s3", "地狱路 · 镇路阎将", "dark_purple", 6000, 26, 0.34, 2.8, 6102, FX_ST + "," + FX_S + "," + FX_R))

w(os.path.join(HR, "stage1_clear.mcfunction"), r"""
scoreboard players set @s dl_hr_stage 2
execute store result score #hr_show dl_tmp run scoreboard players get @s dl_hr_timer
tellraw @s {"text":"【地狱路】第一段·血煞已破！第二段「血瞳魔」在桥中段（约 0,40,-730）现身，速速前进！","color":"gold","bold":true}
playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1.0 1.2
execute in douluo:slaughter_city positioned 0.5 40 -730 run function douluo:gameplay/shalu/hellroad/spawn_stage2
""")

w(os.path.join(HR, "stage2_clear.mcfunction"), r"""
scoreboard players set @s dl_hr_stage 3
tellraw @s {"text":"【地狱路】第二段·血瞳魔已破！最终段「镇路阎将」镇守前方桥尾（约 0,40,-1010），击破它即可走完地狱路！","color":"gold","bold":true}
playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1.0 1.2
execute in douluo:slaughter_city positioned 0.5 40 -1010 run function douluo:gameplay/shalu/hellroad/spawn_stage3
""")

w(os.path.join(HR, "stage3_clear.mcfunction"), r"""
tag @s remove dl_hr_active
scoreboard players set @s dl_hr_stage 0
tag @s add dl_hellroad_clear
advancement grant @s only douluo:gameplay/shalu/hellroad_clear
scoreboard players add @s dl_gold 150
%s 8
%s 3
title @s title {"text":"地 狱 路 · 通关","color":"gold","bold":true}
title @s subtitle {"text":"“你活着走完了地狱路。”——唐晨","color":"dark_red","italic":true}
title @s times 10 60 20
tellraw @s {"text":"【地狱路】三段拦路恶灵尽数伏诛！奖励：150 金魂币、8 魂环结晶、3 魂骨碎片。","color":"gold","bold":true}
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.9
particle minecraft:dust 0.8 0.1 0.1 1.4 ~ ~1 ~ 2 2 2 0.1 80
""" % (JIE, SHU))

w(os.path.join(HR, "fail.mcfunction"), r"""
tag @s remove dl_hr_active
scoreboard players set @s dl_hr_stage 0
scoreboard players set @s dl_hr_timer 0
execute in douluo:slaughter_city run kill @e[type=!minecraft:player,tag=dl_hr_boss]
execute in douluo:slaughter_city run kill @e[type=minecraft:item_display,tag=dl_hr_model]
title @s subtitle {"text":"试炼失败——时限已尽或离场","color":"red"}
tellraw @s {"text":"【地狱路】试炼失败：时限耗尽或中途离场。返回地狱路南端桥头重新踏上桥面即可再次挑战。","color":"red"}
""")

w(os.path.join(HR, "tick.mcfunction"), r"""
# v132 地狱路限时与分段推进检测（每秒执行）
execute as @a[tag=dl_hr_active] run scoreboard players remove @s dl_hr_timer 1
execute as @a[tag=dl_hr_active,scores={dl_hr_timer=..0}] run function douluo:gameplay/shalu/hellroad/fail
execute as @a[tag=dl_hr_active] unless dimension douluo:slaughter_city run function douluo:gameplay/shalu/hellroad/fail
execute as @a[tag=dl_hr_active,scores={dl_hr_stage=1}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s1] run function douluo:gameplay/shalu/hellroad/stage1_clear
execute as @a[tag=dl_hr_active,scores={dl_hr_stage=2}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s2] run function douluo:gameplay/shalu/hellroad/stage2_clear
execute as @a[tag=dl_hr_active,scores={dl_hr_stage=3}] if entity @e[type=!minecraft:player,tag=dl_hr_boss] unless entity @e[type=!minecraft:player,tag=dl_hr_s3] run function douluo:gameplay/shalu/hellroad/stage3_clear
execute as @a[tag=dl_hr_active] at @s run title @s actionbar [{"text":"地狱路剩余时间：","color":"red"},{"score":{"name":"@s","objective":"dl_hr_timer"},"color":"yellow"},{"text":" 秒","color":"red"}]
""")

# ---------- 唐晨专属演出 ----------
w(os.path.join(SHALU, "tangchen_intro_check.mcfunction"), r"""
# v132 百胜者首次踏入杀神祭坛时的唐晨专属演出（仅一次）
execute in douluo:slaughter_city as @a[tag=dl_hundred,tag=!dl_tangchen_seen,x=-70..70,y=8..42,z=-1320..-1180] run function douluo:gameplay/shalu/tangchen_intro
""")

w(os.path.join(SHALU, "tangchen_intro.mcfunction"), r"""
tag @s add dl_tangchen_seen
title @s title {"text":"杀 戮 之 王 · 唐 晨","color":"dark_red","bold":true}
title @s subtitle {"text":"“百胜者……上前来，让我看看你的器量。”","color":"gold","italic":true}
title @s times 10 60 20
tellraw @s {"text":"【唐晨】“能走完杀戮之都的百胜之路，你身上已有几分杀神的影子。来祭坛中央（44,18,-1244）找我。”","color":"dark_red","italic":true}
playsound douluo:shalu_ambient master @s ~ ~ ~ 1.3 0.6
playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.5 0.6
particle minecraft:dust 0.65 0.05 0.05 1.6 ~ ~1 ~ 3 3 3 0.1 100
""")

# ---------- hundred 演出增强 ----------
p = os.path.join(SHALU, "hundred.mcfunction")
s = open(p, encoding="utf-8").read()
if "唐晨的传音" not in s:
    s = s.rstrip("\n") + """
playsound douluo:shalu_ambient master @s ~ ~ ~ 1.1 0.6
tellraw @s {"text":"【唐晨的传音】“……百胜。有点意思——来杀神祭坛（0,18,-1250），让我看看你配不配接过杀神之名。”","color":"dark_red","italic":true}
"""
open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------- second_tick 挂接 ----------
p = os.path.join(FUN, "global", "second_tick.mcfunction")
s = open(p, encoding="utf-8").read()
if "shalu/milestones" not in s:
    anchor = "execute as @a[scores={dl_shalu_kills=100..}] at @s unless entity @s[tag=dl_hundred] run function douluo:gameplay/shalu/hundred"
    assert anchor in s
    add = anchor + """
# v132 百胜之路：里程碑 / 地狱场主截杀布防 / 对手血怒 / 地狱路试炼 / 唐晨演出
function douluo:gameplay/shalu/milestones
execute in douluo:slaughter_city as @e[type=!minecraft:player,tag=dl_shalu_opp] at @s run function douluo:gameplay/shalu/opp_tick
function douluo:gameplay/shalu/hellroad/tick
function douluo:gameplay/shalu/hellroad/entry
function douluo:gameplay/shalu/tangchen_intro_check"""
    s = s.replace(anchor, add)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("second_tick hooked")

# ---------- load 新增 objectives ----------
p = os.path.join(FUN, "load.mcfunction")
s = open(p, encoding="utf-8").read()
if "dl_shalu_ambush" not in s:
    s = s.rstrip("\n") + """
# v132 百胜之路 / 地狱路 / 战力系统 objectives
scoreboard objectives add dl_shalu_ambush dummy
scoreboard objectives add dl_hr_active dummy
scoreboard objectives add dl_hr_stage dummy
scoreboard objectives add dl_hr_timer dummy
scoreboard objectives add dl_combat_power dummy
"""
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("load objectives added")

# ---------- shalu help 文本 ----------
p = os.path.join(BASE, "functions", "shalu", "help.mcfunction")
s = open(p, encoding="utf-8").read()
old4 = "【地狱杀戮场 · 司仪】(0,40,36)：与他对话可查看规则并点击按钮选择初级「血奴」、中级「血斗士」、高级「血修罗」发起 1v1 竞技场挑战。"
new4 = "【地狱杀戮场 · 司仪】(0,40,36)：与他对话可查看规则并点击按钮选择初级「血奴」(400 血)、中级「血斗士」(1750 血)、高级「血修罗」(4500 血) 发起 1v1 竞技场挑战。"
old5 = "【胜负计数】击败司仪安排的对手记 1 场竞技场胜利；在杀戮之都 PvP 击杀其他玩家也记 1 胜；天斗大斗魂场的 PvP 击杀同样计入 dl_shalu_kills。累计 100 胜自动获得「百胜·杀神」。"
new5 = "【胜负计数】击败司仪安排的对手按档位计胜：初级 +1、中级 +5、高级 +10 胜；每名对手生命低于 35% 会进入「血怒」（力量+速度）；在杀戮之都 / 天斗大斗魂场 PvP 击杀玩家各 +1 胜。累计 100 胜自动获得「百胜·杀神」。"
old6 = "【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药与魂骨碎片。"
new6 = """【黑市】(-250,40,257) 常驻「黑市老板」，旁边的黑市伙计（-252,40,257）可用金魂币购买疗伤药、解毒药与魂骨碎片。
tellraw @s {"text":"【百胜里程碑】首胜(1) / 10 / 30 / 50 / 70 / 90 胜各有金魂币、魂环结晶与魂骨碎片奖励；30、60、90 胜后会惊动「地狱场主」，下次报名竞技场将遭其截杀（击败 +15 / +20 / +25 胜）。","italic":false,"color":"gold"}
tellraw @s {"text":"【地狱路试炼】地狱杀戮场北门外的地狱路长桥南端（约 0,40,-210）踏上桥面即开启试炼：7 分钟内连续击破「血煞 → 血瞳魔 → 镇路阎将」三段拦路恶灵，通关奖励 150 金魂币、8 魂环结晶、3 魂骨碎片（每位玩家限一次）。","italic":false,"color":"red"}"""
for a, b in [(old4, new4), (old5, new5), (old6, new6)]:
    assert a in s, a[:20]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------- talk_shalu_guide 更新 ----------
p = os.path.join(FUN, "story", "talk_shalu_guide.mcfunction")
s = open(p, encoding="utf-8").read()
s = s.replace("2. 地狱杀戮场在正北方，中心坐标 (0,40,0)，场边常驻「司仪」NPC（0,40,36），与他对话可发起 1v1 竞技场挑战；",
              "2. 地狱杀戮场在正北方，中心坐标 (0,40,0)，场边常驻「司仪」NPC（0,40,36），与他对话可发起 1v1 竞技场挑战（初级 +1 胜 / 中级 +5 胜 / 高级 +10 胜）；")
s = s.replace("4. 百胜进度：击败司仪安排的对手 +1 胜，在杀戮之都 PvP 击杀其他玩家也 +1 胜；累计 100 胜触发「百胜·杀神」。",
              "4. 百胜进度：击败司仪安排的对手按档位 +1/+5/+10 胜，里程碑首胜/10/30/50/70/90 胜有奖；30/60/90 胜引来「地狱场主」截杀；累计 100 胜触发「百胜·杀神」。")
s = s.replace("5. 百胜后可前往杀神祭坛（约 0,18,-1250）与唐晨对话，进入独立 Boss 战场挑战杀戮之王。",
              "5. 北门外地狱路长桥（南端约 0,40,-210）可开启限时 7 分钟的三段 Boss Rush；百胜后前往杀神祭坛（约 0,18,-1250）与唐晨对话，进入独立 Boss 战场挑战杀戮之王。")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("all done")
