tag @s add dl_caster
title @s actionbar {"text":"◆ 碧磷毒雾","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^8.8 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..6.3] run damage @s 51.9 minecraft:magic by @p[tag=dl_caster]
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:180,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.2f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_113"],Particle:"minecraft:entity_effect",Color:5149489}
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_113,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 113
execute at @s rotated ~ 0 positioned ^ ^ ^9.6 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_113,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:poison 5 1 true
particle minecraft:dust 0.28 0.92 0.38 1.35 ~ ~0.6 ~ 3.0 0.8 3.0 0.08 70
particle minecraft:item_slime ~ ~0.8 ~ 3.0 0.7 3.0 0.05 55
tag @s remove dl_caster
