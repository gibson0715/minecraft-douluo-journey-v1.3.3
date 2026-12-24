tag @s add dl_caster
title @s actionbar {"text":"◆ 七杀剑阵","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 94 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.8] at @s run damage @s 27 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:wither 6 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] minecraft:slowness 6 2 true
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:strength 12 2 true
effect give @s minecraft:resistance 12 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:140,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.0f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_108"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_108,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 108
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_108,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute at @s positioned ~4.6 ~0.3 ~0.0 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.72 ~0.3 ~2.7 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.42 ~0.3 ~4.37 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.42 ~0.3 ~4.37 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.72 ~0.3 ~2.7 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.6 ~0.3 ~0.0 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.72 ~0.3 ~-2.7 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.42 ~0.3 ~-4.37 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.42 ~0.3 ~-4.37 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.72 ~0.3 ~-2.7 run particle minecraft:dust 0.78 0.88 1.00 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
particle minecraft:dust 0.78 0.88 1.00 1.35 ~ ~1.2 ~ 4.8 2.0 4.8 0.08 100
particle minecraft:sweep_attack ~ ~1 ~ 5 1.2 5 0 10
tag @s remove dl_caster
