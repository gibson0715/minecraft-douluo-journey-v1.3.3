tag @s add dl_caster
title @s actionbar {"text":"◆ 黑影地潭手","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.55 1.2
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:180,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.6f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_122"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_122,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 122
execute at @s rotated ~ 0 positioned ^ ^ ^4.0 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_122,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] at @s run damage @s 210.0 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] minecraft:slowness 10 4 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^1.2
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..9.0] at @s facing entity @p[tag=dl_caster] feet run tp @s ^ ^ ^1.2
particle minecraft:dust 0.40 0.50 0.62 1.35 ~ ~1.24 ~ 3.75 1.7 3.75 0.08 68
particle minecraft:soul_fire_flame ~ ~1.0 ~ 3.375 1.875 3.375 0.09 50
execute at @s positioned ~4.55 ~0.3 ~0.0 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~3.22 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~0.0 ~0.3 ~4.55 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~3.22 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-4.55 ~0.3 ~0.0 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~-0.0 ~0.3 ~-4.55 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
execute at @s positioned ~3.22 ~0.3 ~-3.22 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 24
tag @s remove dl_caster
