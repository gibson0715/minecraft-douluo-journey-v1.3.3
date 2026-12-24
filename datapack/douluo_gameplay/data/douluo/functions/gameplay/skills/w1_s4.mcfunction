tag @s add dl_caster
title @s actionbar {"text":"◆ 大须弥锤·炸环","color":"red","bold":true}
function douluo:gameplay/skills/vfx_ult
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
playsound douluo:true_body master @a ~ ~ ~ 0.65 1.15
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] at @s run damage @s 94 minecraft:player_attack by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] at @s run damage @s 25 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:slowness 8 2 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..16.7] minecraft:weakness 8 2 true
effect give @s minecraft:strength 12 2 true
effect give @s minecraft:resistance 12 2 true
effect give @s minecraft:absorption 12 3 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..13.1] at @s run tp @s ~ ~1.6 ~
particle minecraft:dust 0.95 0.72 0.22 1.35 ~ ~1.2 ~ 4.8 2.0 4.8 0.08 120
particle minecraft:explosion ~ ~1 ~ 1.5 0.8 1.5 0 4
execute at @s positioned ~6.0 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~4.24 ~0.3 ~4.24 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~0.0 ~0.3 ~6.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-4.24 ~0.3 ~4.24 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-6.0 ~0.3 ~0.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-4.24 ~0.3 ~-4.24 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~-0.0 ~0.3 ~-6.0 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
execute at @s positioned ~4.24 ~0.3 ~-4.24 run particle minecraft:dust 0.95 0.72 0.22 1.5 ~ ~ ~ 0.45 0.45 0.45 0.02 34
tag @s remove dl_caster
