tag @s add dl_caster
title @s actionbar {"text":"◆ 鬼影爪","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
execute at @s anchored eyes positioned ^ ^ ^4.5 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..3.9] run damage @s 42.0 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.7] minecraft:blindness 5 0 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..7.7] minecraft:weakness 5 1 true
particle minecraft:dust 0.40 0.50 0.62 1.35 ~ ~1.0 ~ 1.8 1.1 1.8 0.08 45
particle minecraft:smoke ~ ~1 ~ 1.6 0.9 1.6 0.04 28
particle minecraft:soul_fire_flame ~ ~1 ~ 1.4 0.9 1.4 0.04 20
tag @s remove dl_caster
