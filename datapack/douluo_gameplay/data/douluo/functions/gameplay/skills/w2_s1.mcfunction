tag @s add dl_caster
title @s actionbar {"text":"◆ 雷霆龙爪","color":"red","bold":true}
playsound douluo:skill_lightning player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^5.2 run tp @s ~ ~ ~
execute at @s anchored eyes positioned ^ ^ ^3.9 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..4.5] run damage @s 46 minecraft:magic by @p[tag=dl_caster]
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1,limit=3] at @s run damage @s 14.5 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] minecraft:slowness 4 1 true
execute at @s anchored eyes positioned ^ ^ ^2.6 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^5.2 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^7.9 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 0.35 0.62 1.00 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 7
particle minecraft:dust 0.35 0.62 1.00 1.35 ~ ~1.0 ~ 1.8 1.2 1.8 0.08 45
particle minecraft:electric_spark ~ ~1.0 ~ 2.4 1.2 2.4 0.15 45
tag @s remove dl_caster
