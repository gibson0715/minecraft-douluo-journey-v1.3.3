tag @s add dl_caster
title @s actionbar {"text":"◆ 威震四方","color":"red","bold":true}
playsound douluo:skill_metal player @a ~ ~ ~ 1.15 1.0
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.0] at @s run damage @s 112 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^6.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.2] run damage @s 33 minecraft:player_attack by @p[tag=dl_caster]
execute at @s anchored eyes positioned ^ ^ ^11.0 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.6] run damage @s 37.5 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..11.0] minecraft:slowness 7 2 true
particle minecraft:dust 0.78 0.88 1.00 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:crit ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
