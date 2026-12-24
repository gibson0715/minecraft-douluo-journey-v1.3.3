tag @s add dl_caster
title @s actionbar {"text":"◆ 天使领域","color":"red","bold":true}
playsound douluo:skill_holy player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:180,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.8f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_110"],Particle:"minecraft:entity_effect",Color:9740385}
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_110,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 110
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_110,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.5] at @s run damage @s 269.4 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.5] minecraft:glowing 10 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.5] minecraft:weakness 9 3 true
effect give @a[distance=..17] minecraft:regeneration 17 3 true
effect give @a[distance=..17] minecraft:absorption 17 4 true
particle minecraft:dust 1.00 0.88 0.48 1.35 ~ ~1.3599999999999999 ~ 4.2 1.8499999999999999 4.2 0.08 77
particle minecraft:end_rod ~ ~1.0 ~ 3.7800000000000002 2.1 3.7800000000000002 0.09 58
execute at @s positioned ~5.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.54 ~0.3 ~3.54 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~5.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.54 ~0.3 ~3.54 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-5.0 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.54 ~0.3 ~-3.54 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-5.0 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.54 ~0.3 ~-3.54 run particle minecraft:dust 1.00 0.88 0.48 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s anchored eyes positioned ^ ^ ^1.7 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^3.4 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.1 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.8 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.5 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.2 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^11.9 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.6 run particle minecraft:dust 1.00 0.88 0.48 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
tag @s remove dl_caster
