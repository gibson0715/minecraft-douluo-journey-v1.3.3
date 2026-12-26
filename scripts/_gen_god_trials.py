from pathlib import Path
root=Path(r'D:\Users\32088\桌面\mc\work_gameplay\git_repo_v133\datapack\douluo_gameplay\data\douluo\functions\gameplay\god')
root.mkdir(parents=True, exist_ok=True)
files={}

def title_line(t,color='gold'):
    return f'title @s title {{"text":"{t}","color":"{color}","bold":true,"italic":false}}'
def sub(t,color='yellow'):
    return f'title @s subtitle {{"text":"{t}","color":"{color}","italic":false}}'

files['ensure_realm.mcfunction'] = '''# V1.4.0 神域：一次性构建五座神考殿
execute unless data storage douluo:god_realm {built:1b} unless data storage douluo:god_realm {loading:1b} run function douluo:gameplay/god/begin_rebuild
'''
files['begin_rebuild.mcfunction'] = '''data modify storage douluo:god_realm loading set value 1b
execute in douluo:god_realm run forceload add -64 -74 64 58
'''
files['finish_rebuild.mcfunction'] = '''execute in douluo:god_realm run function douluo:gameplay/god/build_realm
data modify storage douluo:god_realm built set value 1b
data remove storage douluo:god_realm loading
execute in douluo:god_realm run forceload remove -64 -74 64 58
'''
files['trial_has_food.mcfunction'] = '''tag @s remove dl_god_ready
scoreboard players set #gf1 dl_tmp 0
scoreboard players set #gf2 dl_tmp 0
scoreboard players set #gf3 dl_tmp 0
scoreboard players set #gf4 dl_tmp 0
scoreboard players set #gf5 dl_tmp 0
execute store result score #gf1 dl_tmp run clear @s minecraft:bread 0
execute store result score #gf2 dl_tmp run clear @s minecraft:cooked_beef 0
execute store result score #gf3 dl_tmp run clear @s minecraft:golden_apple 0
execute store result score #gf4 dl_tmp run clear @s minecraft:cake 0
execute store result score #gf5 dl_tmp run clear @s minecraft:honey_bottle 0
execute if score #gf1 dl_tmp matches 1.. if score #gf2 dl_tmp matches 1.. if score #gf3 dl_tmp matches 1.. if score #gf4 dl_tmp matches 1.. if score #gf5 dl_tmp matches 1.. run tag @s add dl_god_ready
'''
files['trial_has_jiucai.mcfunction'] = '''tag @s remove dl_god_ready
scoreboard players set #j1 dl_tmp 0
scoreboard players set #j2 dl_tmp 0
scoreboard players set #j3 dl_tmp 0
scoreboard players set #j4 dl_tmp 0
scoreboard players set #j5 dl_tmp 0
scoreboard players set #j6 dl_tmp 0
scoreboard players set #j7 dl_tmp 0
scoreboard players set #j8 dl_tmp 0
scoreboard players set #j9 dl_tmp 0
execute store result score #j1 dl_tmp run clear @s minecraft:red_dye 0
execute store result score #j2 dl_tmp run clear @s minecraft:orange_dye 0
execute store result score #j3 dl_tmp run clear @s minecraft:yellow_dye 0
execute store result score #j4 dl_tmp run clear @s minecraft:lime_dye 0
execute store result score #j5 dl_tmp run clear @s minecraft:blue_dye 0
execute store result score #j6 dl_tmp run clear @s minecraft:purple_dye 0
execute store result score #j7 dl_tmp run clear @s minecraft:magenta_dye 0
execute store result score #j8 dl_tmp run clear @s minecraft:cyan_dye 0
execute store result score #j9 dl_tmp run clear @s minecraft:pink_dye 0
execute if score #j1 dl_tmp matches 1.. if score #j2 dl_tmp matches 1.. if score #j3 dl_tmp matches 1.. if score #j4 dl_tmp matches 1.. if score #j5 dl_tmp matches 1.. if score #j6 dl_tmp matches 1.. if score #j7 dl_tmp matches 1.. if score #j8 dl_tmp matches 1.. if score #j9 dl_tmp matches 1.. run tag @s add dl_god_ready
'''

def gate():
    return '''execute if score @s dl_god_done matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","color":"red","italic":false}
execute if score @s dl_god_id matches 1.. run tellraw @s {"text":"你已继承神位，一位魂师只能拥有一个神位。","color":"red","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 unless score @s dl_story matches 15.. run tellraw @s {"text":"神位试炼在主线《蚀魂暗线》完结后才会开启，请先完成主线。","color":"yellow","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. unless score @s dl_power matches 90.. run tellraw @s {"text":"神位试炼需魂力达到 90 级。","color":"yellow","italic":false}
execute if score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. unless score @s dl_rings matches 9.. run tellraw @s {"text":"神位试炼需九环圆满（吸收九枚魂环）。","color":"yellow","italic":false}
'''
COND='score @s dl_god_done matches 0 if score @s dl_god_id matches 0 if score @s dl_story matches 15.. if score @s dl_power matches 90.. if score @s dl_rings matches 9..'
COND_N='score @s dl_god_done matches 0 if score @s dl_god_id matches 0'

def trial_start(num,key,extra_cond='',extra_msg='',food_check=False,jiucai_check=False):
    files[f'trial_start_{key}.mcfunction']=(
        f'execute if score @s dl_god_trial matches {num} run function douluo:gameplay/god/resume_trial\n'
        f'execute unless score @s dl_god_trial matches {num} run function douluo:gameplay/god/trial_begin_check_{key}\n')
    s=gate()
    if extra_cond:
        s+=f'execute if {COND} unless {extra_cond} run tellraw @s {{"text":"{extra_msg}","color":"yellow","italic":false}}\n'
    if food_check:
        s+='function douluo:gameplay/god/trial_has_food\n'
        s+=f'execute if {COND} unless entity @s[tag=dl_god_ready] run tellraw @s {{"text":"食神考：请先备齐 面包、熟牛排、金苹果、蛋糕、蜂蜜瓶 各 1。","color":"yellow","italic":false}}\n'
        s+=f'execute if {COND} if entity @s[tag=dl_god_ready] run function douluo:gameplay/god/begin_trial_{key}\n'
        s+='tag @s remove dl_god_ready\n'
    elif jiucai_check:
        s+='function douluo:gameplay/god/trial_has_jiucai\n'
        s+=f'execute if {COND} unless entity @s[tag=dl_god_ready] run tellraw @s {{"text":"九彩神女考：请先备齐 红/橙/黄/绿/蓝/紫/品红/青/粉 染料各 1。","color":"yellow","italic":false}}\n'
        s+=f'execute if {COND} if entity @s[tag=dl_god_ready] run function douluo:gameplay/god/begin_trial_{key}\n'
        s+='tag @s remove dl_god_ready\n'
    else:
        cond=COND+(f' if {extra_cond}' if extra_cond else '')
        s+=f'execute if {cond} run function douluo:gameplay/god/begin_trial_{key}\n'
    files[f'trial_begin_check_{key}.mcfunction']=s
    return files[f'trial_start_{key}.mcfunction']

files['trial_start_asura.mcfunction']=trial_start(2,'asura','entity @s[tag=dl_killing_domain_awakened]','修罗神考：需在杀戮之都达成百胜、觉醒杀神领域并击败杀戮之王唐晨。')
files['trial_start_angel.mcfunction']=trial_start(3,'angel','entity @s[tag=dl_boss_bi_dong_win]','天使神考：需先在武魂城教皇殿击败教皇·比比东。')
files['trial_start_rakshasa.mcfunction']=trial_start(4,'rakshasa','entity @s[tag=dl_boss_whale_win]','罗刹神考：需先前往瀚海城港口外海击败深海魔鲸王。')
files['trial_start_food.mcfunction']=trial_start(5,'food',food_check=True)
files['trial_start_jiucai.mcfunction']=trial_start(6,'jiucai',jiucai_check=True)

files['resume_trial.mcfunction']='''execute if score @s dl_god_trial matches 2 run function douluo:gameplay/god/resume_asura
execute if score @s dl_god_trial matches 3 run function douluo:gameplay/god/resume_angel
execute if score @s dl_god_trial matches 4 run function douluo:gameplay/god/resume_rakshasa
execute if score @s dl_god_trial matches 5 run function douluo:gameplay/god/resume_food
execute if score @s dl_god_trial matches 6 run function douluo:gameplay/god/resume_jiucai
'''

sites={2:('asura','修罗剑冢','-48.5 -20.0 -4.5 180 0'),3:('angel','天使圣殿','48.5 -20.0 -4.5 180 0'),4:('rakshasa','罗刹魔殿','-30.5 -20.0 52.5 180 0'),5:('food','食神宴阁','30.5 -20.0 53.5 180 0'),6:('jiucai','九彩莲台','0.5 -20.0 -45.5 180 0')}
CLEAN='''tag @s remove dl_gt_asura_boss_spawned
tag @s remove dl_gt_angel_boss_spawned
tag @s remove dl_gt_rakshasa_boss_spawned
tag @s remove dl_gt_food_done_1
tag @s remove dl_gt_food_done_2
tag @s remove dl_gt_food_done_3
tag @s remove dl_gt_food_done_4
tag @s remove dl_gt_food_done_5
'''
for num,(key,label,tp) in sites.items():
    files[f'begin_trial_{key}.mcfunction']=f'''scoreboard players set @s dl_god_trial {num}
scoreboard players set @s dl_god_trial_p 0
{CLEAN}function douluo:gameplay/god/ensure_realm
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
execute in douluo:god_realm run tp @s {tp}
{title_line("神 位 考 验 · " + label)}
{sub("主线已完结 · 完成神域试炼以继承神位")}
tellraw @s {{"text":"【{label}】试炼已开启。按 L 可暂时离开神域，进度会保留；回到对应 NPC 处可继续试炼。","color":"gold","italic":false}}
'''
    files[f'resume_{key}.mcfunction']=f'''function douluo:gameplay/god/ensure_realm
tag @s remove dl_gt_{key}_boss_spawned
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
execute in douluo:god_realm run tp @s {tp}
tellraw @s {{"text":"【{label}】已返回试炼场，当前进度已保留。","color":"gold","italic":false}}
'''

def bar(text,color='gold'):
    return f'title @s actionbar {{"text":"{text}","color":"{color}","bold":true}}'

# 修罗
for i,tip in enumerate(['西侧剑碑已共鸣（1/3）','东侧剑碑已共鸣（2/3）','北侧剑碑已共鸣（3/3）· 修罗剑影现身'],1):
    files[f'step_asura_{i}.mcfunction']=f'''scoreboard players set @s dl_god_trial_p {i}
playsound minecraft:block.respawn_anchor.charge master @s ~ ~ ~ 1 1.2
particle minecraft:flame ~ ~1 ~ 0.8 1.0 0.8 0.02 28
{bar(tip)}
'''
files['spawn_asura_boss.mcfunction']='''tag @s add dl_gt_asura_boss_spawned
execute in douluo:god_realm run summon minecraft:ravager -47.5 -20.0 -25.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:12000.0d},{Name:"minecraft:generic.attack_damage",Base:26.0d},{Name:"minecraft:generic.movement_speed",Base:0.29d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:12000.0f,CustomName:'{"text":"修罗剑影","italic":false,"color":"dark_red","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_god_boss","dl_gt_boss","dl_gt_asura_boss"]}
title @s title {"text":"修罗剑影 · 现世","color":"dark_red","bold":true}
title @s subtitle {"text":"击败剑冢中的修罗剑影","color":"gold"}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.9 0.72
'''
files['pass_asura.mcfunction']='''scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_asura_boss]
tag @s remove dl_gt_asura_boss_spawned
title @s title {"text":"修 罗 试 炼 · 圆 满","color":"dark_red","bold":true}
title @s subtitle {"text":"剑意归心 · 修罗神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.8
function douluo:gameplay/god/ascend_asura
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
'''
# 天使
for i,nm in enumerate(['南','东','北','西'],1):
    files[f'step_angel_{i}.mcfunction']=f'''scoreboard players set @s dl_god_trial_p {i}
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.45
particle minecraft:end_rod ~ ~1 ~ 0.6 1.0 0.6 0.03 20
{bar(f"{nm}方圣火台已点亮（{i}/4）")}
'''
files['spawn_angel_boss.mcfunction']='''tag @s add dl_gt_angel_boss_spawned
execute in douluo:god_realm run summon minecraft:ravager 48.5 -20.0 -27.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:12000.0d},{Name:"minecraft:generic.attack_damage",Base:24.0d},{Name:"minecraft:generic.movement_speed",Base:0.28d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:12000.0f,CustomName:'{"text":"堕天使幻影","italic":false,"color":"gold","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_god_boss","dl_gt_boss","dl_gt_angel_boss"]}
title @s title {"text":"堕天使幻影 · 降 临","color":"gold","bold":true}
title @s subtitle {"text":"以圣光驱散堕天使的暗影","color":"yellow"}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.9 0.92
'''
files['pass_angel.mcfunction']='''scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_angel_boss]
tag @s remove dl_gt_angel_boss_spawned
title @s title {"text":"天 使 试 炼 · 圆 满","color":"gold","bold":true}
title @s subtitle {"text":"圣光洗礼 · 天使神位传承","color":"yellow"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.95
function douluo:gameplay/god/ascend_angel
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
'''
# 罗刹
for i in range(1,4):
    files[f'step_rakshasa_{i}.mcfunction']=f'''scoreboard players set @s dl_god_trial_p {i}
playsound minecraft:block.respawn_anchor.deplete master @s ~ ~ ~ 1 0.82
particle minecraft:soul_fire_flame ~ ~1 ~ 0.6 0.9 0.6 0.02 22
{bar(f"魔纹封印已解开（{i}/3）", "dark_purple")}
'''
files['spawn_rakshasa_boss.mcfunction']='''tag @s add dl_gt_rakshasa_boss_spawned
execute in douluo:god_realm run summon minecraft:ravager -29.5 -20.0 31.5 {Attributes:[{Name:"minecraft:generic.max_health",Base:12000.0d},{Name:"minecraft:generic.attack_damage",Base:28.0d},{Name:"minecraft:generic.movement_speed",Base:0.29d},{Name:"minecraft:generic.knockback_resistance",Base:0.75d},{Name:"minecraft:generic.follow_range",Base:48.0d}],Health:12000.0f,CustomName:'{"text":"罗刹魔影","italic":false,"color":"dark_purple","bold":true}',CustomNameVisible:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Tags:["dl_god_boss","dl_gt_boss","dl_gt_rakshasa_boss"]}
title @s title {"text":"罗刹魔影 · 降 临","color":"dark_purple","bold":true}
title @s subtitle {"text":"斩断罗刹魔影 · 直面杀戮本源","color":"gold"}
title @s times 8 50 16
playsound douluo:true_body master @s ~ ~ ~ 0.9 0.66
'''
files['pass_rakshasa.mcfunction']='''scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_rakshasa_boss]
tag @s remove dl_gt_rakshasa_boss_spawned
title @s title {"text":"罗 刹 试 炼 · 圆 满","color":"dark_purple","bold":true}
title @s subtitle {"text":"魔渊归于沉寂 · 罗刹神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 0.7
function douluo:gameplay/god/ascend_rakshasa
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
'''
# 食神
foods=[('1','minecraft:bread','面包'),('2','minecraft:cooked_beef','熟牛排'),('3','minecraft:golden_apple','金苹果'),('4','minecraft:cake','蛋糕'),('5','minecraft:honey_bottle','蜂蜜瓶')]
for i,item,name in foods:
    files[f'food_take_{i}.mcfunction']=f'''scoreboard players set #god_food_tmp dl_tmp 0
execute store result score #god_food_tmp dl_tmp run clear @s {item} 0
execute unless score #god_food_tmp dl_tmp matches 1.. run tellraw @s {{"text":"五味台尚缺：{name} ×1","color":"yellow","italic":false}}
execute if score #god_food_tmp dl_tmp matches 1.. run clear @s {item} 1
execute if score #god_food_tmp dl_tmp matches 1.. run tag @s add dl_gt_food_done_{i}
execute if score #god_food_tmp dl_tmp matches 1.. run scoreboard players add @s dl_god_trial_p 1
execute if score #god_food_tmp dl_tmp matches 1.. run playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 0.9
execute if score #god_food_tmp dl_tmp matches 1.. run particle minecraft:happy_villager ~ ~1 ~ 0.5 0.5 0.5 0.02 12
execute if score #god_food_tmp dl_tmp matches 1.. run title @s actionbar {{"text":"已呈上：{name}","color":"gold","bold":true}}
execute if score @s dl_god_trial matches 5 if score @s dl_god_trial_p matches 5.. run function douluo:gameplay/god/pass_food
'''
files['pass_food.mcfunction']='''scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
tag @s remove dl_gt_food_done_1
tag @s remove dl_gt_food_done_2
tag @s remove dl_gt_food_done_3
tag @s remove dl_gt_food_done_4
tag @s remove dl_gt_food_done_5
title @s title {"text":"食 神 试 炼 · 圆 满","color":"gold","bold":true}
title @s subtitle {"text":"五味调和 · 食神神位传承","color":"yellow"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 1.05
function douluo:gameplay/god/ascend_food
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
'''
# 九彩
for i in range(1,10):
    pitch=round(0.8+i*0.06,2)
    files[f'step_jiucai_{i}.mcfunction']=f'''scoreboard players set @s dl_god_trial_p {i}
playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 {pitch}
particle minecraft:end_rod ~ ~1 ~ 0.5 0.8 0.5 0.02 16
execute if score @s dl_god_trial_p matches 1..8 run title @s actionbar {{"text":"九彩莲瓣已点亮 {i} / 9","color":"light_purple","bold":true}}
execute if score @s dl_god_trial_p matches 9.. run function douluo:gameplay/god/pass_jiucai
'''
files['pass_jiucai.mcfunction']='''scoreboard players set @s dl_god_trial 0
scoreboard players set @s dl_god_trial_p 0
clear @s minecraft:red_dye 1
clear @s minecraft:orange_dye 1
clear @s minecraft:yellow_dye 1
clear @s minecraft:lime_dye 1
clear @s minecraft:blue_dye 1
clear @s minecraft:purple_dye 1
clear @s minecraft:magenta_dye 1
clear @s minecraft:cyan_dye 1
clear @s minecraft:pink_dye 1
title @s title {"text":"九 彩 试 炼 · 圆 满","color":"light_purple","bold":true}
title @s subtitle {"text":"九色归一 · 九彩神女神位传承","color":"gold"}
title @s times 8 55 18
playsound douluo:true_body master @s ~ ~ ~ 1.0 1.15
function douluo:gameplay/god/ascend_jiucai
execute in douluo:god_realm run tp @s 0.5 -20.0 0.5 0 0
'''

t=[]
for i in range(1,4):
    t.append(f'execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches {i-1} at @s if entity @e[type=minecraft:marker,tag=dl_gt_asura_s{i},distance=..2.6] run function douluo:gameplay/god/step_asura_{i}')
t+=['execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 3 unless entity @s[tag=dl_gt_asura_boss_spawned] run function douluo:gameplay/god/spawn_asura_boss',
'execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_asura_boss_spawned] unless entity @e[type=!minecraft:player,tag=dl_gt_asura_boss] run function douluo:gameplay/god/pass_asura',
'execute if score @s dl_god_trial matches 2 if score @s dl_god_trial_p matches 0..2 run title @s actionbar {"text":"修罗剑冢 · 参悟剑碑 ","color":"dark_red","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"gold"},{"text":" / 3","color":"white"}]}']
for i in range(1,5):
    t.append(f'execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches {i-1} at @s if entity @e[type=minecraft:marker,tag=dl_gt_angel_s{i},distance=..2.6] run function douluo:gameplay/god/step_angel_{i}')
t+=['execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 4 unless entity @s[tag=dl_gt_angel_boss_spawned] run function douluo:gameplay/god/spawn_angel_boss',
'execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 4 if entity @s[tag=dl_gt_angel_boss_spawned] unless entity @e[type=!minecraft:player,tag=dl_gt_angel_boss] run function douluo:gameplay/god/pass_angel',
'execute if score @s dl_god_trial matches 3 if score @s dl_god_trial_p matches 0..3 run title @s actionbar {"text":"天使圣殿 · 点亮圣火 ","color":"gold","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 4","color":"white"}]}']
for i in range(1,4):
    t.append(f'execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches {i-1} at @s if entity @e[type=minecraft:marker,tag=dl_gt_rakshasa_s{i},distance=..2.6] run function douluo:gameplay/god/step_rakshasa_{i}')
t+=['execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 3 unless entity @s[tag=dl_gt_rakshasa_boss_spawned] run function douluo:gameplay/god/spawn_rakshasa_boss',
'execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 3 if entity @s[tag=dl_gt_rakshasa_boss_spawned] unless entity @e[type=!minecraft:player,tag=dl_gt_rakshasa_boss] run function douluo:gameplay/god/pass_rakshasa',
'execute if score @s dl_god_trial matches 4 if score @s dl_god_trial_p matches 0..2 run title @s actionbar {"text":"罗刹魔殿 · 解开魔纹 ","color":"dark_purple","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 3","color":"white"}]}']
for i in range(1,6):
    t.append(f'execute if score @s dl_god_trial matches 5 unless entity @s[tag=dl_gt_food_done_{i}] at @s if entity @e[type=minecraft:marker,tag=dl_gt_food_s{i},distance=..2.6] run function douluo:gameplay/god/food_take_{i}')
t.append('execute if score @s dl_god_trial matches 5 run title @s actionbar {"text":"食神宴阁 · 已呈五味 ","color":"gold","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"yellow"},{"text":" / 5","color":"white"}]}')
for i in range(1,10):
    t.append(f'execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches {i-1} at @s if entity @e[type=minecraft:marker,tag=dl_gt_jiucai_s{i},distance=..2.2] run function douluo:gameplay/god/step_jiucai_{i}')
t.append('execute if score @s dl_god_trial matches 6 if score @s dl_god_trial_p matches 0..8 run title @s actionbar {"text":"九彩莲台 · 按序踏瓣 ","color":"light_purple","extra":[{"score":{"name":"@s","objective":"dl_god_trial_p"},"color":"gold"},{"text":" / 9","color":"white"}]}')
files['trial_tick.mcfunction']='\n'.join(t)+'\n'

# 更新 load / god tick / second_tick / dungeon exit
load=root.parent/'load.mcfunction'
s=load.read_text(encoding='utf-8')
if 'dl_god_trial' not in s:
    load.write_text(s.rstrip()+'\nscoreboard objectives add dl_god_trial dummy\nscoreboard objectives add dl_god_trial_p dummy\nscoreboard objectives add dl_god_trial_tmp dummy\n',encoding='utf-8')
gt=root/'tick.mcfunction'
s=gt.read_text(encoding='utf-8')
if 'trial_tick' not in s:
    gt.write_text(s.rstrip()+'\nexecute if score @s dl_god_trial matches 1.. at @s if dimension douluo:god_realm run function douluo:gameplay/god/trial_tick\n',encoding='utf-8')
st=root.parent/'global/second_tick.mcfunction'
s=st.read_text(encoding='utf-8')
if 'god_realm' not in s:
    anchor='execute if score #v1304_slow dl_tick matches 1 run function douluo:gameplay/seagod/ensure_realm\n'
    add='execute if data storage douluo:god_realm {loading:1b} run function douluo:gameplay/god/finish_rebuild\nexecute if score #v1304_slow dl_tick matches 1 run function douluo:gameplay/god/ensure_realm\n'
    st.write_text(s.replace(anchor,anchor+add),encoding='utf-8')
ex=root.parent/'dungeon/exit.mcfunction'
s=ex.read_text(encoding='utf-8')
if 'exit_god_realm' not in s:
    ex.write_text(s.rstrip()+'\nexecute if dimension douluo:god_realm run function douluo:gameplay/dungeon/exit_god_realm\n',encoding='utf-8')
files['../dungeon/exit_god_realm.mcfunction']='''execute in douluo:god_realm run kill @e[type=!minecraft:player,tag=dl_gt_boss]
tag @s remove dl_gt_asura_boss_spawned
tag @s remove dl_gt_angel_boss_spawned
tag @s remove dl_gt_rakshasa_boss_spawned
execute in minecraft:overworld run tp @s -1822 66 542 0 0
tellraw @s {"text":"你已离开神域，回到圣魂村。神位试炼进度保持；回到对应神殿 NPC 处可继续试炼。","color":"gold","italic":false}
'''

for rel,content in files.items():
    p=(root/rel).resolve()
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding='utf-8')
print('wrote',len(files),'files')