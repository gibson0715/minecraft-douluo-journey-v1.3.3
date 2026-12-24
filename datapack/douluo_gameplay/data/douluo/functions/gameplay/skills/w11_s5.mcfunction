tag @s add dl_caster
title @s actionbar {"text":"◆ 死亡毒雾","color":"green","bold":true}
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:160,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.8f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_121"],Particle:"minecraft:entity_effect",Color:5149489}
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_121,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 121
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_121,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.5] at @s run damage @s 148.8 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] minecraft:poison 12 4 true
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:item_slime ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
