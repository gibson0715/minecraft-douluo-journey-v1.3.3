tag @s add dl_caster
title @s actionbar {"text":"◆ 死亡领域","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] at @s run damage @s 82.3 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:poison 10 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:slowness 8 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..14.9] minecraft:weakness 8 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:160,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.2f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_120"],Particle:"minecraft:entity_effect",Color:5149489}
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_120,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 120
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_120,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @s minecraft:absorption 12 2 true
effect give @s minecraft:resistance 10 1 true
execute at @s positioned ~4.8 ~0.3 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.88 ~0.3 ~2.82 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.48 ~0.3 ~4.57 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.48 ~0.3 ~4.57 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.88 ~0.3 ~2.82 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.8 ~0.3 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-3.88 ~0.3 ~-2.82 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.48 ~0.3 ~-4.57 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.48 ~0.3 ~-4.57 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~3.88 ~0.3 ~-2.82 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~0.9 ~ 4.4 1.2 4.4 0.08 80
particle minecraft:item_slime ~ ~1 ~ 4 0.9 4 0.05 45
tag @s remove dl_caster
