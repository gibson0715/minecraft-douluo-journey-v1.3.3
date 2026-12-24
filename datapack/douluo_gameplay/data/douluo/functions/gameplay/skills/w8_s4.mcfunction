tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 碧磷蛇皇真身","color":"green","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] at @s run damage @s 102.7 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:poison 12 3 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:wither 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:slowness 9 2 true
execute at @s rotated ~ 0 positioned ^ ^ ^6.1 run summon minecraft:area_effect_cloud ~ ~1 ~ {Duration:180,WaitTime:0,ReapplicationDelay:2147483647,Radius:4.8f,RadiusPerTick:0f,Tags:["dl_cl","dl_cl_114"],Particle:"minecraft:entity_effect",Color:5149489}
execute at @s rotated ~ 0 positioned ^ ^ ^6.1 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_114,distance=..1.5,sort=nearest,limit=1] run scoreboard players set @s dl_cl_id 114
execute at @s rotated ~ 0 positioned ^ ^ ^6.1 as @e[type=minecraft:area_effect_cloud,tag=dl_cl_114,distance=..1.5,sort=nearest,limit=1] run scoreboard players operation @s dl_cl_owner = @p[tag=dl_caster] dl_pid
effect give @s minecraft:resistance 12 2 true
effect give @s minecraft:regeneration 12 2 true
execute at @s positioned ~5.6 ~0.35 ~0.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~4.53 ~0.35 ~3.29 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~1.73 ~0.35 ~5.33 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-1.73 ~0.35 ~5.33 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-4.53 ~0.35 ~3.29 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.6 ~0.35 ~0.0 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-4.53 ~0.35 ~-3.29 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-1.73 ~0.35 ~-5.33 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~1.73 ~0.35 ~-5.33 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~4.53 ~0.35 ~-3.29 run particle minecraft:dust 0.28 0.92 0.38 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
particle minecraft:dust 0.28 0.92 0.38 1.35 ~ ~1.0 ~ 5.0 1.8 5.0 0.08 100
particle minecraft:item_slime ~ ~1.2 ~ 5.2 1.8 5.2 0.09 85
tag @s remove dl_caster
