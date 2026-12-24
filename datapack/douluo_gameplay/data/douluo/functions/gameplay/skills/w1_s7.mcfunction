tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 器魂真身·昊天真身","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
effect give @s minecraft:strength 16 3 true
effect give @s minecraft:resistance 16 2 true
effect give @s minecraft:absorption 16 4 true
effect give @s minecraft:speed 16 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] at @s run damage @s 233.8 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] minecraft:slowness 8 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.0] at @s run tp @s ~ ~1.6 ~
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~1.24 ~ 3.75 1.7 3.75 0.08 68
particle minecraft:crit ~ ~1.0 ~ 3.375 1.875 3.375 0.09 50
execute at @s positioned ~4.55 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~3.22 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~4.55 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~3.22 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.55 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-4.55 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s remove dl_caster
