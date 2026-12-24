tag @s add dl_caster
title @s actionbar {"text":"◆ 幽冥突刺","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^10.5 run tp @s ~ ~ ~
execute as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] at @s run damage @s 42.0 minecraft:player_attack by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] minecraft:weakness 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..8.1] minecraft:slowness 4 1 true
effect give @s minecraft:speed 6 1 true
particle minecraft:dust 0.50 0.28 0.82 1.35 ~ ~0.9 ~ 1.6 1.0 1.6 0.08 45
particle minecraft:sweep_attack ~ ~1 ~ 1.6 0.7 1.6 0 3
particle minecraft:smoke ~ ~0.8 ~ 1.2 1 1.2 0.04 24
tag @s remove dl_caster
