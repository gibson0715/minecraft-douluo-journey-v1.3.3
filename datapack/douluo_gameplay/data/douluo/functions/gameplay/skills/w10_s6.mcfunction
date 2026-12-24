tag @s add dl_caster
title @s actionbar {"text":"◆ 金蕊泛流霞","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] at @s run damage @s 174.2 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] minecraft:slowness 8 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] minecraft:glowing 10 0 true
execute at @s rotated ~ 0 positioned ^ ^ ^3.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:160,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.2f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_118"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^3.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_118,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 118
execute at @s rotated ~ 0 positioned ^ ^ ^3.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_118,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
particle minecraft:dust 1.00 0.80 0.28 1.35 ~ ~1.12 ~ 3.3 1.5499999999999998 3.3 0.08 59
particle minecraft:end_rod ~ ~1.0 ~ 2.9699999999999998 1.65 2.9699999999999998 0.09 42
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 1.00 0.80 0.28 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
