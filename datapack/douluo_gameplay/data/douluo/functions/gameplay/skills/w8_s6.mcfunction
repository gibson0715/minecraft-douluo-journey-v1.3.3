tag @s add dl_caster
title @s actionbar {"text":"◆ 碧磷迷阵","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:160,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.8f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_115"],Particle:"minecraft:entity_effect",Color:5578058}
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_115,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 115
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_115,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] at @s run damage @s 165.0 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] minecraft:poison 10 3 true
particle minecraft:dust 0.28 0.92 0.38 1.35 ~ ~1.12 ~ 3.3 1.5499999999999998 3.3 0.08 59
particle minecraft:item_slime ~ ~1.0 ~ 2.9699999999999998 1.65 2.9699999999999998 0.09 42
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.28 0.92 0.38 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
