tag @s add dl_caster
title @s actionbar {"text":"◆ 邪火凤凰真身","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_fire player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14] at @s run damage @s 94 minecraft:on_fire by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.6] at @s run damage @s 27 minecraft:magic by @p[tag=dl_caster]
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:160,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.2f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_105"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_105,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 105
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_105,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @s minecraft:fire_resistance 20 0 true
effect give @s minecraft:regeneration 12 2 true
effect give @s minecraft:absorption 12 2 true
particle minecraft:dust 1.00 0.38 0.12 1.35 ~ ~1.2 ~ 4.6 2.0 4.6 0.08 110
particle minecraft:flame ~ ~1.5 ~ 5.0 2.0 5.0 0.1 120
execute at @s positioned ~5.8 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~4.1 ~0.3 ~4.1 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~0.0 ~0.3 ~5.8 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~-4.1 ~0.3 ~4.1 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~-5.8 ~0.3 ~0.0 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~-4.1 ~0.3 ~-4.1 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~-0.0 ~0.3 ~-5.8 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
execute at @s positioned ~4.1 ~0.3 ~-4.1 run particle minecraft:dust 1.00 0.38 0.12 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 36
tag @s remove dl_caster
