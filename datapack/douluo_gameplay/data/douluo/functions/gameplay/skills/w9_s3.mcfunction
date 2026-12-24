tag @s add dl_caster
title @s actionbar {"text":"◆ 幽冥裂空斩","color":"aqua","bold":true}
playsound douluo:skill_shadow player @a ~ ~ ~ 1.15 1.0
execute at @s rotated ~ 0 positioned ^ ^ ^14 run tp @s ~ ~ ~
execute at @s anchored eyes positioned ^ ^ ^2.6 as @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..6.3] run damage @s 78.4 minecraft:magic by @p[tag=dl_caster]
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] minecraft:wither 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] minecraft:blindness 5 1 true
effect give @e[type=!minecraft:player,type=!minecraft:item,type=!minecraft:item_display,type=!minecraft:armor_stand,type=!minecraft:marker,type=!minecraft:interaction,type=!minecraft:area_effect_cloud,type=!minecraft:villager,type=!minecraft:iron_golem,distance=..10.4] minecraft:slowness 5 1 true
execute at @s anchored eyes positioned ^ ^ ^2.1 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^4.2 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^6.3 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^8.4 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^10.5 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^12.6 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
execute at @s anchored eyes positioned ^ ^ ^14.7 run particle minecraft:dust 0.50 0.28 0.82 1.4 ~ ~0.0 ~ 0.22 0.22 0.22 0.02 8
particle minecraft:dust 0.50 0.28 0.82 1.35 ~ ~1.0 ~ 3.0 1.5 3.0 0.08 65
particle minecraft:sweep_attack ~ ~1 ~ 3.4 0.9 3.4 0 6
tag @s remove dl_caster
