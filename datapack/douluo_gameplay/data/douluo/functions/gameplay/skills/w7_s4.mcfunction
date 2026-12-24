tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 蓝银皇真身","color":"green","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_nature player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] at @s run damage @s 101.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:slowness 10 6 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:poison 10 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:weakness 8 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:180,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.2f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_111"],Particle:"minecraft:entity_effect",Color:5926017}
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_111,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 111
execute at @s rotated ~ 0 positioned ^ ^ ^8.8 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_111,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @s minecraft:regeneration 12 2 true
effect give @s minecraft:absorption 12 2 true
execute at @s positioned ~5.2 ~0.35 ~0.0 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~4.5 ~0.35 ~2.6 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~2.6 ~0.35 ~4.5 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~0.0 ~0.35 ~5.2 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-2.6 ~0.35 ~4.5 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-4.5 ~0.35 ~2.6 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.2 ~0.35 ~0.0 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-4.5 ~0.35 ~-2.6 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-2.6 ~0.35 ~-4.5 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-0.0 ~0.35 ~-5.2 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~2.6 ~0.35 ~-4.5 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~4.5 ~0.35 ~-2.6 run particle minecraft:dust 0.22 0.58 0.98 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
particle minecraft:dust 0.22 0.58 0.98 1.35 ~ ~1.0 ~ 5.2 1.5 5.2 0.08 95
particle minecraft:happy_villager ~ ~0.8 ~ 4.8 1.4 4.8 0.06 45
tag @s remove dl_caster
