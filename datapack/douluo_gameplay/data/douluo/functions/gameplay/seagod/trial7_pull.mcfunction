execute unless score @s dl_seagod matches 7 run tellraw @s {"text":"当前不在第七考。","color":"gray","italic":false}
execute if score @s dl_seagod matches 7 unless dimension douluo:seagod_realm run tellraw @s {"text":"请先进入海神领域，靠近海神祭坛再尝试拔起三叉戟。","color":"yellow","italic":false}
execute as @s at @s if score @s dl_seagod matches 7 if dimension douluo:seagod_realm if entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..8] run function douluo:gameplay/seagod/trial7_pull_ok
execute as @s at @s if score @s dl_seagod matches 7 if dimension douluo:seagod_realm unless entity @e[type=minecraft:marker,tag=dl_sg_altar_marker,distance=..8] run tellraw @s {"text":"距离海神祭坛太远——请靠近祭坛中央再尝试。","color":"yellow","italic":false}
