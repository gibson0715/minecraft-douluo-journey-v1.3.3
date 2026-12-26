# V1.4.0 神位试炼 · 战斗阶段推进（由 god/tick.mcfunction 每 tick 以玩家为执行者调用）
scoreboard players set #gt_hp dl_tmp 0
execute if entity @e[type=!minecraft:player,tag=dl_gt_boss] store result score #gt_hp dl_tmp run data get entity @e[type=!minecraft:player,tag=dl_gt_boss,limit=1] Health 1

# 没有 BOSS 时回收残余随从与阶段标记
execute unless entity @e[type=!minecraft:player,tag=dl_gt_boss] run function douluo:gameplay/god/trial_adds_clean

# ---- 修罗剑冢（试炼 2）----
execute if score @s dl_god_trial matches 2 if score #gt_hp dl_tmp matches 1..8000 unless entity @s[tag=dl_gt_p2] run function douluo:gameplay/god/asura_phase2
execute if score @s dl_god_trial matches 2 if score #gt_hp dl_tmp matches 1..4000 unless entity @s[tag=dl_gt_p3] run function douluo:gameplay/god/asura_phase3
execute if score @s dl_god_trial matches 2 if score #gt_hp dl_tmp matches 1..4000 positioned -48.5 -20.0 -16.5 if entity @s[distance=13..] run title @s actionbar {"text":"离开修罗剑冢气场范围 · 每秒流失魂力","color":"red","bold":true}
execute if score @s dl_god_trial matches 2 if score #gt_hp dl_tmp matches 1..4000 positioned -48.5 -20.0 -16.5 if entity @s[distance=13..] run damage @s 6 minecraft:magic

# ---- 天使圣殿（试炼 3）----
execute if score @s dl_god_trial matches 3 if score #gt_hp dl_tmp matches 1..8000 unless entity @s[tag=dl_gt_p2] run function douluo:gameplay/god/angel_phase2
execute if score @s dl_god_trial matches 3 if score #gt_hp dl_tmp matches 1..4000 unless entity @s[tag=dl_gt_p3] run function douluo:gameplay/god/angel_phase3
execute if score @s dl_god_trial matches 3 if score #gt_hp dl_tmp matches 1..4000 positioned 48.5 -20.0 -16.5 if entity @s[distance=13..] run title @s actionbar {"text":"离开天使圣殿气场范围 · 每秒流失魂力","color":"red","bold":true}
execute if score @s dl_god_trial matches 3 if score #gt_hp dl_tmp matches 1..4000 positioned 48.5 -20.0 -16.5 if entity @s[distance=13..] run damage @s 6 minecraft:magic

# ---- 罗刹魔殿（试炼 4）----
execute if score @s dl_god_trial matches 4 if score #gt_hp dl_tmp matches 1..8000 unless entity @s[tag=dl_gt_p2] run function douluo:gameplay/god/rakshasa_phase2
execute if score @s dl_god_trial matches 4 if score #gt_hp dl_tmp matches 1..4000 unless entity @s[tag=dl_gt_p3] run function douluo:gameplay/god/rakshasa_phase3
execute if score @s dl_god_trial matches 4 if score #gt_hp dl_tmp matches 1..4000 positioned -30.5 -20.0 42.5 if entity @s[distance=13..] run title @s actionbar {"text":"离开罗刹魔殿气场范围 · 每秒流失魂力","color":"red","bold":true}
execute if score @s dl_god_trial matches 4 if score #gt_hp dl_tmp matches 1..4000 positioned -30.5 -20.0 42.5 if entity @s[distance=13..] run damage @s 6 minecraft:magic
