tag @s add dl_caster
execute unless score @s dl_zhen_time matches 1.. run function douluo:gameplay/zhen/begin
title @s actionbar {"text":"◆ 鬼魅真身","color":"aqua","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
effect give @s minecraft:invisibility 12 0 true
effect give @s minecraft:speed 12 2 true
effect give @s minecraft:resistance 12 2 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] at @s run damage @s 106.2 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:blindness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:wither 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:weakness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..15.8] minecraft:levitation 6 1 true
execute at @s positioned ~5.0 ~0.3 ~0.0 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~4.05 ~0.3 ~2.94 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.55 ~0.3 ~4.76 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.55 ~0.3 ~4.76 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.05 ~0.3 ~2.94 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-5.0 ~0.3 ~0.0 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-4.05 ~0.3 ~-2.94 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~-1.55 ~0.3 ~-4.76 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~1.55 ~0.3 ~-4.76 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
execute at @s positioned ~4.05 ~0.3 ~-2.94 run particle minecraft:dust 0.40 0.50 0.62 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 28
particle minecraft:dust 0.40 0.50 0.62 1.35 ~ ~1.2 ~ 4.8 1.6 4.8 0.08 95
particle minecraft:soul_fire_flame ~ ~1 ~ 4.4 1.2 4.4 0.07 55
particle minecraft:smoke ~ ~1 ~ 4 1.4 4 0.08 55
tag @s remove dl_caster
