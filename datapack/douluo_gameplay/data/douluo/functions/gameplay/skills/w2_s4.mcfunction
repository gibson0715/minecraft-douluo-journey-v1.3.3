tag @s add dl_caster
title @s actionbar {"text":"◆ 蓝电霸王龙真身","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_lightning player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.3] at @s run damage @s 94 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] at @s run damage @s 44 minecraft:lightning_bolt by @p[tag=dl_caster]
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:140,WaitTime:0,ReapplicationDelay:2147483647,Radius:3.6f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_101"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_101,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 101
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_101,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @s minecraft:strength 14 2 true
effect give @s minecraft:speed 14 2 true
effect give @s minecraft:resistance 14 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:140,WaitTime:0,ReapplicationDelay:2147483647,Radius:3.6f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_102"],Particle:"minecraft:entity_effect",Color:9740385}
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_102,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 102
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_102,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute at @s anchored eyes positioned ^ ^ ^2.6 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^5.2 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^7.9 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^13.1 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^15.8 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s positioned ~5.5 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~2.75 ~0.3 ~4.76 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-2.75 ~0.3 ~4.76 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-5.5 ~0.3 ~0.0 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-2.75 ~0.3 ~-4.76 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~2.75 ~0.3 ~-4.76 run particle minecraft:dust 0.35 0.62 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
particle minecraft:electric_spark ~ ~1.4 ~ 5.0 2.0 5.0 0.25 90
tag @s remove dl_caster
