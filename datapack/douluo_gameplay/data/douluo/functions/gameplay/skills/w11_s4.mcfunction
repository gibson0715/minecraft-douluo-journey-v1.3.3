tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 死亡蛛皇真身","color":"green","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_poison player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] at @s run damage @s 115.1 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:poison 12 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:wither 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:slowness 10 4 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:blindness 6 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..18.5] minecraft:weakness 8 2 true
effect give @s minecraft:absorption 12 3 true
effect give @s minecraft:resistance 12 2 true
execute at @s positioned ~5.8 ~0.35 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~5.02 ~0.35 ~2.9 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~2.9 ~0.35 ~5.02 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~0.0 ~0.35 ~5.8 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-2.9 ~0.35 ~5.02 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.02 ~0.35 ~2.9 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.8 ~0.35 ~0.0 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-5.02 ~0.35 ~-2.9 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-2.9 ~0.35 ~-5.02 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~-0.0 ~0.35 ~-5.8 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~2.9 ~0.35 ~-5.02 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
execute at @s positioned ~5.02 ~0.35 ~-2.9 run particle minecraft:dust 0.58 0.16 0.68 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 30
particle minecraft:dust 0.58 0.16 0.68 1.35 ~ ~1.1 ~ 5.2 1.6 5.2 0.08 105
particle minecraft:item_slime ~ ~1 ~ 5 1.2 5 0.06 60
tag @s remove dl_caster
