# -*- coding: utf-8 -*-
import os, json

FUN = r"D:\Users\32088\桌面\mc\work_gameplay\datapack\douluo_gameplay\data\douluo\functions\gameplay"
SHALU = os.path.join(FUN, "shalu")
os.makedirs(os.path.join(SHALU, "hellroad"), exist_ok=True)

def w(rel, text):
    p = os.path.join(SHALU, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(text.strip("\n") + "\n")

SHU = r"""give @s minecraft:snowball{CustomModelData:2218,display:{Name:'{"text":"魂骨碎片","italic":false,"color":"gold"}',Lore:['{"text":"五枚可融合为魂骨匣（随机开出百年~百万年魂骨）","italic":false,"color":"gray"}']}} """
JIE = r"""give @s minecraft:snowball{CustomModelData:2217,display:{Name:'{"text":"魂环结晶","italic":false,"color":"aqua"}',Lore:['{"text":"魂环凝聚而成的结晶，悬赏与合成的珍贵材料","italic":false,"color":"gray"}']}} """

# ---------- 1. arena_win_player ----------
w("arena_win_player.mcfunction", r"""
# v132 方案丙·百胜之路：胜场按对手档位计分（初+1 / 中+5 / 高+10；地狱场主截杀 +15 / +20 / +25）
tag @s remove dl_shalu_fighting
execute if score #shalu_tier dl_arena_busy matches 1 run scoreboard players add @s dl_shalu_kills 1
execute if score #shalu_tier dl_arena_busy matches 2 run scoreboard players add @s dl_shalu_kills 5
execute if score #shalu_tier dl_arena_busy matches 3 run scoreboard players add @s dl_shalu_kills 10
execute if score #shalu_tier dl_arena_busy matches 4 run scoreboard players add @s dl_shalu_kills 15
execute if score #shalu_tier dl_arena_busy matches 5 run scoreboard players add @s dl_shalu_kills 20
execute if score #shalu_tier dl_arena_busy matches 6 run scoreboard players add @s dl_shalu_kills 25
tellraw @s [{"text":"◈ 竞技场胜利！百胜进度：","italic":false,"color":"gold","bold":true},{"score":{"name":"@s","objective":"dl_shalu_kills"},"color":"yellow"},{"text":" / 100","italic":false,"color":"gray"}]
execute if score #shalu_tier dl_arena_busy matches 1 run function douluo:gameplay/shalu/reward_t1
execute if score #shalu_tier dl_arena_busy matches 2 run function douluo:gameplay/shalu/reward_t2
execute if score #shalu_tier dl_arena_busy matches 3 run function douluo:gameplay/shalu/reward_t3
execute if score #shalu_tier dl_arena_busy matches 4 run function douluo:gameplay/shalu/reward_amb1
execute if score #shalu_tier dl_arena_busy matches 5 run function douluo:gameplay/shalu/reward_amb2
execute if score #shalu_tier dl_arena_busy matches 6 run function douluo:gameplay/shalu/reward_amb3
""")

# ---------- 2. reward_t1/t2/t3 ----------
w("reward_t1.mcfunction", r"""
scoreboard players add @s dl_gold 5
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 45
""")
w("reward_t2.mcfunction", r"""
scoreboard players add @s dl_gold 40
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 45
""")
w("reward_t3.mcfunction", r"""
scoreboard players add @s dl_gold 80
%s 2
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.8 1.2
particle minecraft:totem_of_undying ~ ~1 ~ 1.2 1.4 1.2 0.15 45
""" % JIE)

w("reward_amb1.mcfunction", r"""
scoreboard players add @s dl_gold 150
%s 6
%s 2
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1.0 1.0
particle minecraft:totem_of_undying ~ ~1 ~ 1.5 1.6 1.5 0.2 60
""" % (JIE, SHU))
w("reward_amb2.mcfunction", r"""
scoreboard players add @s dl_gold 250
%s 10
%s 4
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1.0 1.0
particle minecraft:totem_of_undying ~ ~1 ~ 1.5 1.6 1.5 0.2 60
""" % (JIE, SHU))
w("reward_amb3.mcfunction", r"""
scoreboard players add @s dl_gold 400
%s 16
%s 6
playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1.0 1.0
particle minecraft:totem_of_undying ~ ~1 ~ 1.5 1.6 1.5 0.2 60
""" % (JIE, SHU))

# ---------- 3. spawn_t1/t2/t3 ----------
def patch_spawn(fn, old_hp, new_hp, old_base, new_base, old_atk, new_atk, extra_fx, new_tags=None):
    p = os.path.join(SHALU, fn)
    s = open(p, encoding="utf-8").read()
    old_hp_s = "Health:%sf" % old_hp
    old_base_s = 'Base:%s.0d' % old_base
    old_atk_s = 'Base:%s.0d' % old_atk
    assert old_hp_s in s and old_base_s in s and old_atk_s in s, (fn, "missing")
    s = s.replace(old_hp_s, "Health:%sf" % new_hp).replace(old_base_s, "Base:%s.0d" % new_hp).replace(old_atk_s, "Base:%s.0d" % new_atk)
    old_fx = "ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}]"
    assert old_fx in s
    s = s.replace(old_fx, "ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}," + extra_fx + "]")
    open(p, "w", encoding="utf-8", newline="\n").write(s)

FX_SPEED = "{Id:1,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
FX_RES = "{Id:11,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
FX_STR = "{Id:5,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}"
patch_spawn("spawn_t1.mcfunction", 60, 400, 60, 400, 6, 7, FX_SPEED)
patch_spawn("spawn_t2.mcfunction", 140, 1750, 140, 1750, 10, 13, FX_SPEED + "," + FX_RES)
patch_spawn("spawn_t3.mcfunction", 260, 4500, 260, 4500, 15, 21, FX_STR + "," + FX_SPEED + "," + FX_RES)

# ---------- 4. ambush spawns ----------
def amb_spawn(tag, name, color, hp, atk, speed, scale, cmd, kb=0.5):
    return r"""kill @e[type=minecraft:marker,tag=dl_shalu_anchor,distance=..16]
kill @e[type=!minecraft:player,tag=dl_shalu_opp,distance=..16]
kill @e[type=minecraft:item_display,tag=dl_shalu_opp_model,distance=..16]
summon minecraft:marker ~ ~ ~ {Tags:["dl_shalu_anchor"]}
summon minecraft:husk ~ ~ ~ {Tags:["dl_shalu_opp","%s"],CustomName:'{"text":"%s","italic":false,"color":"%s","bold":true}',CustomNameVisible:1b,ActiveEffects:[{Id:14,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b},{Id:5,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b},{Id:1,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b},{Id:11,Amplifier:0b,Duration:-1,ShowParticles:0b,ShowIcon:0b,Ambient:0b}],PersistenceRequired:1b,Health:%sf,Attributes:[{Name:"minecraft:generic.max_health",Base:%s.0d},{Name:"minecraft:generic.attack_damage",Base:%s.0d},{Name:"minecraft:generic.movement_speed",Base:%sd},{Name:"minecraft:generic.follow_range",Base:64.0d},{Name:"minecraft:generic.knockback_resistance",Base:%sd}],HandItems:[{},{}],HandDropChances:[0.0f,0.0f],ArmorItems:[{},{},{},{}],ArmorDropChances:[0.0f,0.0f,0.0f,0.0f],DeathLootTable:"minecraft:empty",Passengers:[{id:"minecraft:item_display",Tags:["dl_shalu_opp_model","%s_model"],item:{id:"minecraft:amethyst_shard",Count:1b,tag:{CustomModelData:%d}},transformation:{translation:[0f,-0.6125f,0f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],scale:[%sf,%sf,%sf]},view_range:12.0f}]}""" % (tag, name, color, hp, hp, atk, speed, kb, tag, cmd, scale, scale, scale)

w("spawn_amb1.mcfunction", amb_spawn("dl_shalu_opp_a1", "地狱场主 · 赤瞳", "red", 8000, 26, 0.31, 2.2, 6102))
w("spawn_amb2.mcfunction", amb_spawn("dl_shalu_opp_a2", "地狱场主 · 血魇", "dark_red", 20000, 40, 0.32, 2.4, 6101, 0.6))
w("spawn_amb3.mcfunction", amb_spawn("dl_shalu_opp_a3", "地狱场主 · 阎罗", "dark_purple", 45000, 58, 0.33, 2.8, 6102, 0.7))

# ---------- 5. match_spawn ----------
p = os.path.join(SHALU, "match_spawn.mcfunction")
s = open(p, encoding="utf-8").read()
old = "scoreboard players operation #shalu_tier dl_arena_busy = #shalu_pick dl_tmp\ntag @s add dl_shalu_fighting"
new = ("scoreboard players operation #shalu_tier dl_arena_busy = #shalu_pick dl_tmp\n"
       "# v132 地狱场主截杀：待触发的截杀会顶替本次对手档位（4/5/6）\n"
       "execute if score @s dl_shalu_ambush matches 4.. run scoreboard players operation #shalu_tier dl_arena_busy = @s dl_shalu_ambush\n"
       "tag @s add dl_shalu_fighting")
assert old in s
s = s.replace(old, new)
old2 = 'execute in douluo:slaughter_city positioned 0.5 40 8.5 if score #shalu_pick dl_tmp matches 3 run function douluo:gameplay/shalu/spawn_t3'
new2 = old2 + """
execute if score #shalu_tier dl_arena_busy matches 4 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"司仪猛然退后：“今、今日不一般……『地狱场主』亲自下场了！”","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 5 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"司仪脸色惨白：“『地狱场主』再度降临……快跑啊！”","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 6 in douluo:slaughter_city positioned 0.5 40 8.5 run tellraw @a[distance=..120] {"text":"血月骤亮——终焉的『地狱场主』亲临杀戮场，这一战注定血染全场！","italic":false,"color":"dark_red","bold":true}
execute if score #shalu_tier dl_arena_busy matches 4 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb1
execute if score #shalu_tier dl_arena_busy matches 5 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb2
execute if score #shalu_tier dl_arena_busy matches 6 in douluo:slaughter_city positioned 0.5 40 8.5 run function douluo:gameplay/shalu/spawn_amb3"""
assert old2 in s
s = s.replace(old2, new2)
old3 = "scoreboard players set #shalu_pick dl_tmp 0"
new3 = "execute if score @s dl_shalu_ambush matches 4.. run scoreboard players set @s dl_shalu_ambush 0\nscoreboard players set #shalu_pick dl_tmp 0"
assert old3 in s
s = s.replace(old3, new3)
open(p, "w", encoding="utf-8", newline="\n").write(s)

# ---------- 6. milestones + ambush arm ----------
w("milestones.mcfunction", r"""
# v132 方案丙·百胜里程碑（首胜 / 10 / 30 / 50 / 70 / 90 胜）与地狱场主截杀布防检测；每秒执行
execute as @a[scores={dl_shalu_kills=1..}] unless entity @s[tag=dl_ms_1] run function douluo:gameplay/shalu/ms_1
execute as @a[scores={dl_shalu_kills=10..}] unless entity @s[tag=dl_ms_10] run function douluo:gameplay/shalu/ms_10
execute as @a[scores={dl_shalu_kills=30..}] unless entity @s[tag=dl_ms_30] run function douluo:gameplay/shalu/ms_30
execute as @a[scores={dl_shalu_kills=50..}] unless entity @s[tag=dl_ms_50] run function douluo:gameplay/shalu/ms_50
execute as @a[scores={dl_shalu_kills=70..}] unless entity @s[tag=dl_ms_70] run function douluo:gameplay/shalu/ms_70
execute as @a[scores={dl_shalu_kills=90..}] unless entity @s[tag=dl_ms_90] run function douluo:gameplay/shalu/ms_90
execute as @a[scores={dl_shalu_kills=30..}] unless entity @s[tag=dl_amb_arm1] run function douluo:gameplay/shalu/amb_arm_1
execute as @a[scores={dl_shalu_kills=60..}] unless entity @s[tag=dl_amb_arm2] run function douluo:gameplay/shalu/amb_arm_2
execute as @a[scores={dl_shalu_kills=90..}] unless entity @s[tag=dl_amb_arm3] run function douluo:gameplay/shalu/amb_arm_3
""")

MS = {
 "1": ("首胜", 20, 2, 0, "百胜之路 · 首胜"),
 "10": ("十胜", 60, 4, 1, "百胜之路 · 十胜"),
 "30": ("三十胜", 120, 6, 2, "百胜之路 · 三十胜"),
 "50": ("五十胜", 180, 8, 3, "百胜之路 · 五十胜"),
 "70": ("七十胜", 260, 12, 4, "百胜之路 · 七十胜"),
 "90": ("九十胜", 360, 16, 5, "百胜之路 · 九十胜"),
}
for k, (nm, gold, cry, bone, title) in MS.items():
    lines = [
        "tag @s add dl_ms_%s" % k,
        "advancement grant @s only douluo:gameplay/shalu/win_%s" % k,
        "scoreboard players add @s dl_gold %d" % gold,
        "%s %d" % (JIE, cry),
    ]
    if bone:
        lines.append("%s %d" % (SHU, bone))
    lines += [
        'tellraw @s {"text":"【百胜之路】达成里程碑「%s」：奖励 %d 金魂币、%d 魂环结晶%s。","italic":false,"color":"gold","bold":true}' % (nm, gold, cry, ("、%d 魂骨碎片" % bone) if bone else ""),
        'title @s actionbar {"text":"★ 百胜里程碑 · %s（奖励已发放）","color":"gold"}' % nm,
        "playsound minecraft:entity.player.levelup master @s ~ ~ ~ 0.9 1.1",
    ]
    w("ms_%s.mcfunction" % k, "\n".join(lines))

w("amb_arm_1.mcfunction", r"""
tag @s add dl_amb_arm1
scoreboard players set @s dl_shalu_ambush 4
tellraw @s {"text":"【地狱场主】你的杀戮已引来「地狱场主 · 赤瞳」的注意——下次向司仪报名时，他将亲自下场截杀你！","italic":false,"color":"red","bold":true}
""")
w("amb_arm_2.mcfunction", r"""
tag @s add dl_amb_arm2
scoreboard players set @s dl_shalu_ambush 5
tellraw @s {"text":"【地狱场主】血月低鸣，「地狱场主 · 血魇」已在暗处盯上了你——下次报名竞技场时将遭其截杀！","italic":false,"color":"red","bold":true}
""")
w("amb_arm_3.mcfunction", r"""
tag @s add dl_amb_arm3
scoreboard players set @s dl_shalu_ambush 6
tellraw @s {"text":"【地狱场主】九十胜的杀气惊动了终焉的「地狱场主 · 阎罗」——下次报名竞技场，他将亲临取你性命！","italic":false,"color":"dark_red","bold":true}
""")

# ---------- 7. opp_tick (血怒) ----------
w("opp_tick.mcfunction", r"""
# v132 血怒：对手生命低于 35% 时进入血怒（力量 I + 速度 I，一次性）
execute store result score #shalu_hp dl_tmp2 run data get entity @s Health
execute if entity @s[tag=dl_shalu_opp_t1] if score #shalu_hp dl_tmp2 matches ..140 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_t2] if score #shalu_hp dl_tmp2 matches ..612 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_t3] if score #shalu_hp dl_tmp2 matches ..1575 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a1] if score #shalu_hp dl_tmp2 matches ..2800 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a2] if score #shalu_hp dl_tmp2 matches ..7000 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
execute if entity @s[tag=dl_shalu_opp_a3] if score #shalu_hp dl_tmp2 matches ..15750 unless entity @s[tag=dl_shalu_enraged] run function douluo:gameplay/shalu/enrage
""")
w("enrage.mcfunction", r"""
tag @s add dl_shalu_enraged
effect give @s minecraft:strength 999999 0 true
effect give @s minecraft:speed 999999 0 true
particle minecraft:dust 0.7 0.05 0.05 1.3 ~ ~1 ~ 1.3 1.3 1.3 0.05 60
playsound minecraft:entity.wither.spawn master @a ~ ~ ~ 0.9 1.2
tellraw @a[distance=..80] [{"text":"⚡ 血怒爆发！","color":"red","bold":true},{"text":"对手生命垂危，气息暴涨——小心他的反扑！","color":"gold"}]
""")

# ---------- 8. progress / talk_shalu_emcee ----------
w("progress.mcfunction", r"""
tellraw @s [{"text":"◈ 地狱杀戮场战绩：","italic":false,"color":"gold"},{"score":{"name":"@s","objective":"dl_shalu_kills"},"color":"yellow"},{"text":" / 100 胜","italic":false,"color":"gray"}]
tellraw @s {"text":"计分规则：初级·血奴 +1 胜｜中级·血斗士 +5 胜｜高级·血修罗 +10 胜｜地狱场主截杀 +15 / +20 / +25 胜；PvP 击杀玩家 +1 胜。","italic":false,"color":"gray"}
tellraw @s {"text":"里程碑：首胜(1) / 10 / 30 / 50 / 70 / 90 胜各有奖励；30、60、90 胜后会触发「地狱场主」截杀，击败可获厚赏。","italic":false,"color":"gray"}
execute if entity @s[tag=dl_hundred] run tellraw @s {"text":"你已达成百胜·杀神并获得杀神领域，可前往杀神祭坛与唐晨对话挑战。","italic":false,"color":"dark_red","bold":true}
""")

w("../story/talk_shalu_emcee.mcfunction", r"""
tellraw @s {"text":"===== 司仪 · 地狱杀戮场主持 =====","italic":false,"color":"gold","bold":true}
tellraw @s {"text":"“欢迎来到地狱杀戮场！签下生死状，对手随你挑——初、中、高级任选。”","italic":false,"color":"white"}
tellraw @s {"text":"规则：对手会出现在场地中央偏南 (0.5,40,8.5) 并主动攻击你；击败后按档位计入百胜进度：初级 +1 胜、中级 +5 胜、高级 +10 胜，并奖励金魂币。","italic":false,"color":"gray"}
tellraw @s {"text":"同一时间只能进行一场挑战；离开杀戮之都或倒地会被判负。每名对手生命低于 35% 会进入「血怒」（力量 + 速度），务必留好后手。","italic":false,"color":"gray"}
tellraw @s [{"text":"⚔ 初级对手 · 血奴（推荐 Lv.10，400 血 · 7 攻，胜场 +1，5 金魂币）","color":"green","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 110"},"hoverEvent":{"action":"show_text","contents":"召唤初级竞技场对手"}}]
tellraw @s [{"text":"⚔ 中级对手 · 血斗士（推荐 Lv.25，1750 血 · 13 攻，胜场 +5，40 金魂币）","color":"yellow","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 111"},"hoverEvent":{"action":"show_text","contents":"召唤中级竞技场对手"}}]
tellraw @s [{"text":"⚔ 高级对手 · 血修罗（推荐 Lv.45，4500 血 · 21 攻，胜场 +10，80 金魂币 + 2 魂环结晶）","color":"red","bold":true,"clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 112"},"hoverEvent":{"action":"show_text","contents":"召唤高级竞技场对手"}}]
tellraw @s [{"text":"[查看我的百胜进度]","color":"aqua","clickEvent":{"action":"run_command","value":"/trigger dl_trigger set 113"},"hoverEvent":{"action":"show_text","contents":"查看当前胜场 / 100 与计分规则"}}]
""")

print("shalu core done")
