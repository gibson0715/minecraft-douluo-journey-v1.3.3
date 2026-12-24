tag @s add dl_caster
title @s actionbar {"text":"◆ 瞬移","color":"aqua","bold":true}
playsound douluo:skill_agile player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^10 run tp @s ~ ~ ~
effect give @s minecraft:speed 14 3 true
effect give @s minecraft:slow_falling 14 0 true
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..6.5] at @s run damage @s 135.0 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..6.5] minecraft:slowness 7 2 true
particle minecraft:dust 1.00 0.76 0.86 1.35 ~ ~1.0 ~ 2.85 1.4 2.85 0.08 50
particle minecraft:cloud ~ ~1.0 ~ 2.565 1.425 2.565 0.09 34
tag @s remove dl_caster
