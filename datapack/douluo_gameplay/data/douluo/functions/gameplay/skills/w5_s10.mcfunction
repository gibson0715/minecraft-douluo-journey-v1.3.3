tag @s add dl_caster
title @s actionbar {"text":"◆ 神技·人剑合一·七杀领域","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.75 1.1
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.0] at @s run damage @s 62.5 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^5.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.0] run damage @s 81.5 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^10.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..5.2] run damage @s 250 minecraft:player_attack by @p[tag=dl_caster]
execute at @s rotated ~ 0 positioned ^ ^ ^5.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:220,WaitTime:0,ReapplicationDelay:2147483647,Radius:5.0f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_109"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^5.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_109,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 109
execute at @s rotated ~ 0 positioned ^ ^ ^5.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_109,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..12.0] minecraft:slowness 12 4 true
effect give @s minecraft:strength 20 4 true
effect give @s minecraft:speed 20 4 true
effect give @s minecraft:resistance 20 3 true
effect give @s minecraft:absorption 20 5 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.0] at @s run tp @s ~ ~2.2 ~
particle minecraft:dust 0.78 0.88 1.00 1.35 ~ ~1.6 ~ 5.1 2.15 5.1 0.08 95
particle minecraft:crit ~ ~1.0 ~ 4.59 2.55 4.59 0.09 74
execute at @s positioned ~5.9 ~0.3 ~0.0 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~4.17 ~0.3 ~4.17 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.9 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.17 ~0.3 ~4.17 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.9 ~0.3 ~0.0 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.17 ~0.3 ~-4.17 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.9 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~4.17 ~0.3 ~-4.17 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 0.78 0.88 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
